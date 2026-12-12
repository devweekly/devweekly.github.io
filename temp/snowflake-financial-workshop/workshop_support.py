"""Shared helpers used by the real-market-data Snowflake workshop notebooks."""

from __future__ import annotations

import re
from pathlib import Path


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
    """Find temp/snowflake-financial-workshop from either repo-root or notebook cwd."""
    cwd = Path.cwd().resolve()
    for base in (cwd, *cwd.parents):
        for candidate in (base / "temp" / "snowflake-financial-workshop",
                          base / "snowflake-financial-workshop"):
            if (candidate / "workshop_support.py").is_file():
                return candidate
    raise FileNotFoundError(
        "Cannot locate temp/snowflake-financial-workshop. "
        "Run Jupyter from the repository or one of its temp workshop directories."
    )


def curated_file(name: str) -> Path:
    if Path(name).name != name:
        raise ValueError("Only a file name is allowed.")
    path = find_workshop_dir() / "data" / "curated" / name
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} does not exist. Run download_market_data.py first; see the shared workshop README."
        )
    return path


def load_parquet_to_temp_table(cursor, file_path: str | Path, table_name: str,
                               ddl: str = MARKET_BARS_DDL):
    """PUT a local Parquet file to the user stage and COPY it into a temp table.

    Uses the same Snowflake connection created by the Proxy Voting POC helper.
    No storage integration, external stage, or account-level object creation is required.
    """
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,120}", table_name.upper()):
        raise ValueError(f"Unsafe Snowflake table identifier: {table_name!r}")

    table = table_name.upper()
    path = Path(file_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)

    # A user stage avoids requiring CREATE STAGE or an external cloud-storage integration.
    stage_path = f"@~/DEVWEEKLY_FINANCE_WORKSHOP/{table}"
    local_uri = path.as_posix().replace("'", "''")
    uploaded = False
    try:
        cursor.execute(
            f"PUT 'file://{local_uri}' {stage_path} AUTO_COMPRESS=FALSE OVERWRITE=TRUE"
        )
        uploaded = True
        cursor.execute(f"CREATE OR REPLACE TEMPORARY TABLE {table} ({ddl})")
        cursor.execute(
            f"COPY INTO {table} FROM {stage_path}/ "
            "FILE_FORMAT=(TYPE=PARQUET) "
            "MATCH_BY_COLUMN_NAME=CASE_INSENSITIVE "
            "ON_ERROR='ABORT_STATEMENT'"
        )
        return cursor.fetchall()
    finally:
        # Do not leave staged financial data behind when COPY or table creation fails.
        if uploaded:
            cursor.execute(f"REMOVE {stage_path}/")
