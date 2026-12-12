"""Shared helpers for public-data driven Snowflake finance workshops."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

import pandas as pd

MARKET_BARS_DDL = """
    TICKER VARCHAR(16),
    BAR_TS_ET TIMESTAMP_NTZ,
    TRADING_DATE DATE,
    OPEN FLOAT,
    HIGH FLOAT,
    LOW FLOAT,
    CLOSE FLOAT,
    VOLUME NUMBER(38, 0),
    SOURCE VARCHAR(32),
    DATA_VERSION VARCHAR(16)
"""

def find_workshop_dir() -> Path:
    cwd = Path.cwd().resolve()
    for base in (cwd, *cwd.parents):
        for candidate in (
            base / "temp" / "snowflake-finance-workshop",
            base / "snowflake-finance-workshop",
        ):
            if (candidate / "workshop_support.py").is_file():
                return candidate
    raise FileNotFoundError("Cannot locate temp/snowflake-finance-workshop.")

def curated_file(name: str) -> Path:
    if Path(name).name != name:
        raise ValueError("Only a curated file name is allowed.")
    path = find_workshop_dir() / "data" / "curated" / name
    if not path.is_file():
        raise FileNotFoundError(f"{path} is missing. Run the relevant downloader from this directory.")
    return path

def latest_curated(prefix: str, suffix: str = ".parquet") -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_*.-]+", prefix):
        raise ValueError("Unsafe file prefix.")
    matches = sorted((find_workshop_dir() / "data" / "curated").glob(prefix + suffix))
    if not matches:
        raise FileNotFoundError(
            f"No curated file matching {prefix}{suffix}. Run download_open_financial_data.py first."
        )
    return matches[-1]

def _safe_table_name(name: str) -> str:
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,120}", name.upper()):
        raise ValueError(f"Unsafe Snowflake table name: {name!r}")
    return name.upper()

def _safe_column_name(name: str) -> str:
    result = re.sub(r"[^A-Z0-9_]", "_", str(name).upper()).strip("_")
    if not result or not re.match(r"^[A-Z_]", result):
        result = "C_" + result
    if not re.fullmatch(r"[A-Z_][A-Z0-9_]{0,250}", result):
        raise ValueError(f"Unsafe DataFrame column: {name!r}")
    return result

def dataframe_ddl(frame: pd.DataFrame) -> str:
    columns = []
    for name, dtype in frame.dtypes.items():
        column = _safe_column_name(name)
        if pd.api.types.is_bool_dtype(dtype):
            sql_type = "BOOLEAN"
        elif pd.api.types.is_integer_dtype(dtype):
            sql_type = "NUMBER(38,0)"
        elif pd.api.types.is_float_dtype(dtype):
            sql_type = "FLOAT"
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            sql_type = "TIMESTAMP_NTZ"
        else:
            sql_type = "VARCHAR"
        columns.append(f"{column} {sql_type}")
    if not columns:
        raise ValueError("Cannot load an empty DataFrame with no columns.")
    names = [line.split(" ", 1)[0] for line in columns]
    if len(names) != len(set(names)):
        raise ValueError("Multiple source columns normalize to the same Snowflake identifier.")
    return ",\n".join(columns)

def load_parquet_to_table(cursor, file_path: str | Path, table_name: str,
                          ddl: str = MARKET_BARS_DDL, transient: bool = False):
    table = _safe_table_name(table_name)
    path = Path(file_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    stage = f"@~/DEVWEEKLY_FINANCE_WORKSHOP/{table}"
    local_uri = path.as_posix().replace("'", "''")
    uploaded = False
    try:
        cursor.execute(f"PUT 'file://{local_uri}' {stage} AUTO_COMPRESS=FALSE OVERWRITE=TRUE")
        uploaded = True
        table_type = "TRANSIENT " if transient else ""
        cursor.execute(f"CREATE OR REPLACE {table_type}TABLE {table} ({ddl})")
        cursor.execute(
            f"COPY INTO {table} FROM {stage}/ "
            "FILE_FORMAT=(TYPE=PARQUET) "
            "MATCH_BY_COLUMN_NAME=CASE_INSENSITIVE "
            "ON_ERROR='ABORT_STATEMENT'"
        )
        return cursor.fetchall()
    finally:
        if uploaded:
            cursor.execute(f"REMOVE {stage}/")

def load_parquet_to_temp_table(cursor, file_path: str | Path, table_name: str,
                               ddl: str = MARKET_BARS_DDL):
    table = _safe_table_name(table_name)
    path = Path(file_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    stage = f"@~/DEVWEEKLY_FINANCE_WORKSHOP/{table}"
    local_uri = path.as_posix().replace("'", "''")
    uploaded = False
    try:
        cursor.execute(f"PUT 'file://{local_uri}' {stage} AUTO_COMPRESS=FALSE OVERWRITE=TRUE")
        uploaded = True
        cursor.execute(f"CREATE OR REPLACE TEMPORARY TABLE {table} ({ddl})")
        cursor.execute(
            f"COPY INTO {table} FROM {stage}/ "
            "FILE_FORMAT=(TYPE=PARQUET) "
            "MATCH_BY_COLUMN_NAME=CASE_INSENSITIVE "
            "ON_ERROR='ABORT_STATEMENT'"
        )
        return cursor.fetchall()
    finally:
        if uploaded:
            cursor.execute(f"REMOVE {stage}/")

def load_dataframe_to_table(cursor, frame: pd.DataFrame, table_name: str,
                            transient: bool = False, order_by: Iterable[str] | None = None,
                            random_seed: int | None = None):
    """Persist a selected DataFrame as local Parquet, then PUT/COPY it into a Snowflake table.

    Columns are sanitized and the Parquet schema determines Snowflake SQL types.
    """
    table = _safe_table_name(table_name)
    data = frame.copy()
    data.columns = [_safe_column_name(c) for c in data.columns]
    if len(data.columns) != len(set(data.columns)):
        raise ValueError("Multiple source columns normalize to the same Snowflake identifier.")
    if order_by:
        keys = [_safe_column_name(c) for c in order_by if _safe_column_name(c) in data.columns]
        if keys:
            data = data.sort_values(keys, kind="mergesort")
    if random_seed is not None:
        data = data.sample(frac=1, random_state=random_seed).reset_index(drop=True)
    if data.empty:
        raise ValueError(f"No rows to load into {table}.")
    upload_dir = find_workshop_dir() / "data" / "curated" / "_snowflake_uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = upload_dir / f"{table.lower()}.parquet"
    data.to_parquet(path, index=False, compression="zstd")
    return load_parquet_to_table(cursor, path, table, dataframe_ddl(data), transient=transient)

def load_open_finance_bundle(cursor, prefix: str, include_market: bool = True):
    """Load all downloaded business-domain Parquets as transient tables for one Notebook session."""
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,40}", prefix.upper()):
        raise ValueError("Unsafe table prefix.")
    root = find_workshop_dir() / "data" / "curated"
    tables = {}
    files: dict[str, Path] = {}
    if include_market:
        files["MARKET_BARS"] = curated_file("market_bars_clean_ordered.parquet")
    patterns = {
        "FUND_NAV": "sec_fund_accounting_*.parquet",
        "FUND_HOLDINGS": "sec_fund_holdings_*.parquet",
        "FUND_MONTHLY_RETURNS": "sec_fund_monthly_returns_*.parquet",
        "FUND_REFERENCE": "sec_fund_series_class.parquet",
        "TREASURY_YIELDS": "treasury_par_yield_curve.parquet",
        "COUNTRY_ESG": "worldbank_esg_indicators.parquet",
        "EPA_PARENT": "epa_ghgrp_facility_parent_company.parquet",
    }
    for logical_name, pattern in patterns.items():
        matches = sorted(root.glob(pattern))
        if matches:
            files[logical_name] = matches[-1]
    emissions = sorted(
        p for p in root.glob("epa_ghgrp_*.parquet")
        if "parent_company" not in p.name.lower()
    )
    if emissions:
        # Load every normalized EPA sheet as its own table. A single largest-sheet
        # alias is also provided for the introductory sample query.
        featured_emissions = max(emissions, key=lambda p: p.stat().st_size)
        files["EPA_EMISSIONS"] = featured_emissions
        detail_index = 0
        for path in emissions:
            if path == featured_emissions:
                continue  # The featured alias already loads this workbook sheet.
            detail_index += 1
            slug = re.sub(r"[^A-Z0-9_]+", "_", path.stem.upper()).strip("_")
            slug = slug[:55]
            files[f"EPA_DETAIL_{detail_index:02d}_{slug}"] = path

    required = {"FUND_NAV", "FUND_HOLDINGS", "FUND_MONTHLY_RETURNS",
                "FUND_REFERENCE", "TREASURY_YIELDS", "COUNTRY_ESG"}
    missing = sorted(required - set(files))
    if missing:
        raise FileNotFoundError(
            f"Open finance datasets missing: {missing}. Run "
            "'python download_open_financial_data.py' after downloading the market bars."
        )

    for logical_name, path in files.items():
        table = f"{prefix.upper()}_{logical_name}"
        frame = pd.read_parquet(path)
        # Rewrite a local upload Parquet with sanitized Snowflake-safe column names.
        # This matters for spreadsheet headers that start with digits or contain punctuation;
        # COPY BY NAME must see the same names used in CREATE TABLE.
        result = load_dataframe_to_table(cursor, frame, table, transient=True)
        tables[logical_name] = table
        count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{logical_name}: {path.name} -> {table} ({count:,} rows); COPY={result}")
    return tables
