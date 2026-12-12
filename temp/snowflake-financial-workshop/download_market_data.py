#!/usr/bin/env python3
"""Download and prepare real 1-minute U.S. equity/ETF bars for Snowflake workshops.

Source: HF Data Library (https://hfdatalibrary.com/).
The API returns a complete per-ticker Parquet file; date filtering happens locally.
No downloaded market data is written to the Git repository.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - requirements.txt installs this
    load_dotenv = None

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw" / "market_bars"
CURATED_DIR = ROOT / "data" / "curated"
API_BASE = "https://api.hfdatalibrary.com/v1"
DEFAULT_SYMBOLS = ["AAPL", "MSFT", "NVDA", "AMZN", "META", "JPM", "GS", "SPY", "QQQ", "TLT"]
DEFAULT_START = "2023-01-01"


def load_local_env() -> None:
    """Load the shared Proxy Voting POC .env without overriding shell variables."""
    if load_dotenv is None:
        return
    candidates = [
        ROOT.parent / "snowflake-proxy-voting-poc" / ".env",
        ROOT / ".env",
    ]
    for env_file in candidates:
        if env_file.exists():
            # Load the POC credentials first, then supplement them with a workshop-local
            # .env if needed. Existing shell variables always take precedence.
            load_dotenv(env_file, override=False)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_ticker(session: requests.Session, ticker: str, version: str,
                    api_key: str) -> tuple[Path, dict]:
    """Download one whole-ticker Parquet file and return its local provenance."""
    if not re.fullmatch(r"[A-Za-z0-9.-]{1,20}", ticker):
        raise ValueError(f"Invalid ticker symbol: {ticker!r}")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    target = RAW_DIR / f"{ticker.upper()}_{version}.parquet"
    url = f"{API_BASE}/bars/{ticker.upper()}"
    response = session.get(
        url,
        headers={"X-API-Key": api_key},
        params={"version": version},
        stream=True,
        timeout=(20, 300),
    )

    if response.status_code == 401:
        raise RuntimeError("HF_DATA_API_KEY is invalid or expired. Free API keys expire every 30 days.")
    if response.status_code == 403:
        raise RuntimeError("HF Data Library access denied. Verify the email and complete the free account profile.")
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    if "application/octet-stream" not in content_type and "parquet" not in content_type.lower():
        sample = response.text[:300] if response.text else ""
        raise RuntimeError(f"Expected a Parquet response, received {content_type!r}: {sample}")

    temporary = target.with_suffix(".parquet.part")
    try:
        with temporary.open("wb") as output:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    output.write(chunk)
        # Validate the file before replacing the previous copy.
        preview = pd.read_parquet(temporary, columns=["datetime"])
        if preview.empty:
            raise RuntimeError(f"No rows returned for {ticker} ({version}).")
        temporary.replace(target)
    finally:
        if temporary.exists():
            temporary.unlink()

    metadata = {
        "ticker": ticker.upper(),
        "version": version,
        "url": url,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "bytes": target.stat().st_size,
        "sha256": sha256_file(target),
    }
    return target, metadata


def normalize_bars(path: Path, ticker: str, version: str,
                   start: str | None, end: str | None) -> pd.DataFrame:
    """Normalize the documented HF schema while preserving source-quality defects."""
    frame = pd.read_parquet(path)
    expected = {"datetime", "Open", "High", "Low", "Close", "Volume"}
    missing = expected.difference(frame.columns)
    if missing:
        raise ValueError(f"{path.name} is missing required columns: {sorted(missing)}")

    # HF Data Library documents datetime as Eastern Time. Keep it as local wall time
    # and load it into Snowflake TIMESTAMP_NTZ; do not silently relabel it as UTC.
    bar_ts = pd.to_datetime(frame["datetime"], errors="coerce")
    valid_ts = bar_ts.notna()
    frame = frame.loc[valid_ts].copy()
    frame["bar_ts_et"] = bar_ts.loc[valid_ts].values
    frame["trading_date"] = frame["bar_ts_et"].dt.date

    if start:
        frame = frame.loc[frame["trading_date"] >= pd.Timestamp(start).date()]
    if end:
        frame = frame.loc[frame["trading_date"] <= pd.Timestamp(end).date()]

    if "source" in frame.columns:
        source = frame["source"].astype("string")
    else:
        source = pd.Series("unknown", index=frame.index, dtype="string")

    result = pd.DataFrame(
        {
            "ticker": ticker.upper(),
            "bar_ts_et": frame["bar_ts_et"],
            "trading_date": frame["trading_date"],
            "open": pd.to_numeric(frame["Open"], errors="coerce"),
            "high": pd.to_numeric(frame["High"], errors="coerce"),
            "low": pd.to_numeric(frame["Low"], errors="coerce"),
            "close": pd.to_numeric(frame["Close"], errors="coerce"),
            "volume": pd.to_numeric(frame["Volume"], errors="coerce"),
            "source": source,
            "data_version": version,
        }
    )
    # Do not drop duplicate timestamps or invalid OHLC rows here. The raw version
    # is intentionally useful for data-quality and deduplication exercises.
    return result


def write_parquet(frame: pd.DataFrame, path: Path) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(path, index=False, compression="zstd")
    return {
        "path": str(path.relative_to(ROOT)),
        "rows": int(len(frame)),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "min_trading_date": str(frame["trading_date"].min()) if not frame.empty else None,
        "max_trading_date": str(frame["trading_date"].max()) if not frame.empty else None,
    }


def main() -> int:
    load_local_env()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symbols", default=",".join(DEFAULT_SYMBOLS),
                        help="Comma-separated tickers. Default: AAPL,MSFT,NVDA,JPM,SPY")
    parser.add_argument("--versions", default="clean", choices=["raw", "clean", "both"],
                        help="clean is the default analytics set; use both to compare source and cleaned bars.")
    parser.add_argument("--start", default=DEFAULT_START,
                        help=f"First Eastern trading date (default {DEFAULT_START}).")
    parser.add_argument("--end", default=None,
                        help="Last Eastern trading date, inclusive. Default: latest available.")
    parser.add_argument("--api-key", default=os.getenv("HF_DATA_API_KEY"),
                        help="HF Data Library API key. Prefer HF_DATA_API_KEY in the local POC .env.")
    args = parser.parse_args()

    if not args.api_key:
        parser.error(
            "HF_DATA_API_KEY is required. Register for the free HF Data Library API key, "
            "then add HF_DATA_API_KEY=... to temp/snowflake-proxy-voting-poc/.env."
        )
    if args.start:
        pd.Timestamp(args.start)
    if args.end:
        pd.Timestamp(args.end)
        if args.start and pd.Timestamp(args.end) < pd.Timestamp(args.start):
            parser.error("--end must not be earlier than --start")

    symbols = [item.strip().upper() for item in args.symbols.split(",") if item.strip()]
    versions = ["raw", "clean"] if args.versions == "both" else [args.versions]
    if not symbols:
        parser.error("At least one ticker must be supplied.")

    session = requests.Session()
    session.headers.update({"User-Agent": "devweekly-snowflake-financial-workshop/1.0"})
    retry = Retry(
        total=5,
        connect=5,
        read=5,
        status=5,
        backoff_factor=1.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    downloads: list[dict] = []
    outputs: list[dict] = []

    for version in versions:
        ticker_frames = []
        for ticker in symbols:
            print(f"Downloading {ticker} ({version}) ...", flush=True)
            raw_path, metadata = download_ticker(session, ticker, version, args.api_key)
            bars = normalize_bars(raw_path, ticker, version, args.start, args.end)
            metadata["rows_in_requested_range"] = int(len(bars))
            metadata["min_trading_date"] = str(bars["trading_date"].min()) if not bars.empty else None
            metadata["max_trading_date"] = str(bars["trading_date"].max()) if not bars.empty else None
            metadata["source_counts"] = {
                str(source): int(count)
                for source, count in bars["source"].value_counts(dropna=False).items()
            }
            downloads.append(metadata)
            if bars.empty:
                print(f"  no rows in requested date range for {ticker}", flush=True)
                continue
            ticker_frames.append(bars)
            print(f"  {len(bars):,} rows; {raw_path.stat().st_size / 1024 / 1024:.1f} MiB downloaded", flush=True)

        if not ticker_frames:
            raise RuntimeError(f"No bars found for version={version} and the requested symbols/date range.")

        combined = pd.concat(ticker_frames, ignore_index=True)
        ordered = combined.sort_values(["ticker", "bar_ts_et"], kind="mergesort").reset_index(drop=True)
        shuffled = combined.sample(frac=1, random_state=42).reset_index(drop=True)

        outputs.append({
            "version": version,
            "ordered": write_parquet(ordered, CURATED_DIR / f"market_bars_{version}_ordered.parquet"),
            "shuffled": write_parquet(shuffled, CURATED_DIR / f"market_bars_{version}_shuffled.parquet"),
        })

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "HF Data Library",
        "source_url": "https://hfdatalibrary.com/",
        "citation": "Elkassabgi, A. (2026). HF Data Library: Free 1-Minute Intraday U.S. Equity Data. Zenodo. https://doi.org/10.5281/zenodo.19501604",
        "symbols": symbols,
        "start_date_inclusive": args.start,
        "end_date_inclusive": args.end,
        "timestamp_semantics": "bar_ts_et is Eastern Time without timezone; use Snowflake TIMESTAMP_NTZ and treat it as America/New_York local time.",
        "downloads": downloads,
        "curated_outputs": outputs,
    }
    CURATED_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = CURATED_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nWrote {manifest_path.relative_to(ROOT)}")
    print("Downloaded data stays under data/ and is excluded from Git.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except requests.HTTPError as exc:
        print(f"HTTP error while downloading market data: {exc}", file=sys.stderr)
        raise SystemExit(2)
