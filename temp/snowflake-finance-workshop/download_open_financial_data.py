#!/usr/bin/env python3
"""Download public fund accounting, fund reference, pricing and ESG datasets.

Outputs raw source files under data/raw and normalized Parquet under data/curated.
SEC_USER_AGENT must identify the downloader and provide a monitored contact address.
SEC N-PORT quarter ZIP files are large; --skip-nport is available for a light first run.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, time, zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
RAW, CURATED = ROOT / "data/raw", ROOT / "data/curated"
SEC_PAGE = "https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets"
SEC_SERIES = "https://www.sec.gov/files/investment/data/other/investment-company-series-class-information/investment-company-series-class-2026.csv"
TREASURY = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
EPA_SUMMARY = "https://www.epa.gov/system/files/other-files/2024-10/2023_data_summary_spreadsheets.zip"
EPA_PARENT = "https://www.epa.gov/system/files/other-files/2024-10/ghgp_data_parent_company.xlsb"
WB = "https://api.worldbank.org/v2"

def load_shared_environment():
    """Load the same local POC .env used by the other workshop downloaders."""
    candidates = [
        Path.cwd() / ".env",
        ROOT.parent / "snowflake-proxy-voting-poc" / ".env",
    ]
    try:
        from dotenv import load_dotenv
    except ImportError:
        load_dotenv = None
    for env_file in candidates:
        if env_file.is_file():
            if load_dotenv:
                load_dotenv(env_file, override=False)
            else:
                for line in env_file.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
            print(f"Loaded shared environment: {env_file}")
            return env_file
    return None

load_shared_environment()

def headers(sec=False):
    user_agent = os.getenv("SEC_USER_AGENT") if sec else os.getenv("WORKSHOP_HTTP_USER_AGENT", "Snowflake Finance Workshop data downloader")
    if sec and not user_agent:
        raise RuntimeError("Set SEC_USER_AGENT to an identifying application name and monitored contact address before downloading SEC files.")
    return {"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"}

def download(url, path, sec=False, overwrite=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size and not overwrite:
        print(f"Using cached {path.name}: {path.stat().st_size/1024**2:.1f} MiB")
        return path
    tmp = path.with_suffix(path.suffix + ".part")
    with requests.get(url, headers=headers(sec), stream=True, timeout=(30, 300)) as res:
        res.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in res.iter_content(1024*1024):
                if chunk:
                    f.write(chunk)
    tmp.replace(path)
    print(f"Downloaded {path.name}: {path.stat().st_size/1024**2:.1f} MiB")
    return path

def parquet(df, filename):
    path = CURATED / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False, compression="zstd")
    print(f"{filename}: {len(df):,} rows")
    return path

def norm_cols(df):
    df = df.copy()
    df.columns = [re.sub(r"_+", "_", re.sub(r"[^A-Z0-9]+", "_", str(c).strip().upper())).strip("_") for c in df.columns]
    return df

def latest_nport_url():
    page = requests.get(SEC_PAGE, headers=headers(True), timeout=60)
    page.raise_for_status()
    urls = re.findall(r"""href=["']([^"']*(?:20\d{2}q[1-4]_nport\.zip))["']""", page.text, flags=re.I)
    names = sorted({u.rsplit("/", 1)[-1].lower() for u in urls})
    if not names:
        raise RuntimeError("No N-PORT ZIP link found on SEC data page.")
    name = names[-1]
    return name.split("_")[0], urljoin("https://www.sec.gov", next(u for u in urls if u.rsplit("/", 1)[-1].lower() == name))

def nport_table(zf, name):
    members = [n for n in zf.namelist() if Path(n).stem.upper() == name and Path(n).suffix.lower() in {".tsv", ".txt", ".tab"}]
    if not members:
        raise FileNotFoundError(f"N-PORT table {name} missing. Tables present: {[Path(x).name for x in zf.namelist() if Path(x).suffix.lower() in {'.tsv','.txt','.tab'}][:30]}")
    with zf.open(members[0]) as stream:
        return norm_cols(pd.read_csv(stream, sep="\t", dtype=str, keep_default_na=False, low_memory=False))

def _join_distinct_identifiers(values):
    """Collapse identifier rows to one holding row without multiplying holding value."""
    items = sorted({
        str(value).strip()
        for value in values
        if value is not None and pd.notna(value) and str(value).strip()
    })
    return "|".join(items) if items else None

def pull_nport(quarter="latest", overwrite=False):
    if quarter.lower() == "latest":
        q, url = latest_nport_url()
    else:
        if not re.fullmatch(r"20\d{2}q[1-4]", quarter.lower()):
            raise ValueError("Use --nport-quarter latest or e.g. 2026q2")
        q = quarter.lower()
        url = f"https://www.sec.gov/files/dera/data/form-n-port-data-sets/{q}_nport.zip"

    zip_path = download(url, RAW/f"sec_nport_{q}.zip", sec=True, overwrite=overwrite)
    with zipfile.ZipFile(zip_path) as zf:
        submission = nport_table(zf, "SUBMISSION")
        registrant = nport_table(zf, "REGISTRANT")
        info = nport_table(zf, "FUND_REPORTED_INFO")
        holdings = nport_table(zf, "FUND_REPORTED_HOLDING")
        identifiers = nport_table(zf, "IDENTIFIERS")
        monthly_returns = nport_table(zf, "MONTHLY_TOTAL_RETURN")

    # SUBMISSION, REGISTRANT and FUND_REPORTED_INFO are one row per accession.
    # MONTHLY_TOTAL_RETURN is a separate fact: up to three rows per accession.
    # Joining it into this fund-grain table would multiply each NAV/asset-liability row.
    nav = submission.merge(
        registrant, on="ACCESSION_NUMBER", how="left", suffixes=("", "_REG"),
        validate="one_to_one",
    )
    nav = nav.merge(
        info, on="ACCESSION_NUMBER", how="left", suffixes=("", "_FUND"),
        validate="one_to_one",
    )

    nav_date_cols = ["FILING_DATE", "REPORT_DATE", "REPORT_ENDING_PERIOD"]
    for col in nav_date_cols:
        if col in nav:
            nav[col] = pd.to_datetime(nav[col], errors="coerce")

    numeric_nav_cols = [
        col for col in nav.columns
        if col in {
            "TOTAL_ASSETS", "TOTAL_LIABILITIES", "NET_ASSETS",
            "ASSETS_ATTRBT_TO_MISC_SECURITY", "ASSETS_INVESTED",
        }
    ]
    for col in numeric_nav_cols:
        nav[col] = pd.to_numeric(nav[col].replace("", pd.NA), errors="coerce")

    # IDENTIFIERS is one-to-many by HOLDING_ID. Collapse it before joining to
    # FUND_REPORTED_HOLDING so an issuer with ISIN + other IDs remains one position.
    identifier_columns = [
        col for col in identifiers.columns
        if col not in {"HOLDING_ID", "IDENTIFIERS_ID"}
    ]
    identifier_one = (
        identifiers.groupby("HOLDING_ID", as_index=False)[identifier_columns]
        .agg(_join_distinct_identifiers)
    )

    position_dates = submission[
        [col for col in [
            "ACCESSION_NUMBER", "FILING_DATE", "REPORT_DATE",
            "REPORT_ENDING_PERIOD", "SUB_TYPE",
        ] if col in submission.columns]
    ]
    series_columns = [
        col for col in ["ACCESSION_NUMBER", "SERIES_ID", "SERIES_NAME", "SERIES_LEI"]
        if col in info.columns
    ]
    registrant_columns = [
        col for col in ["ACCESSION_NUMBER", "CIK", "REGISTRANT_NAME", "FILE_NUM", "LEI"]
        if col in registrant.columns
    ]

    positions = holdings.merge(
        identifier_one, on="HOLDING_ID", how="left", validate="many_to_one",
    )
    positions = positions.merge(
        info[series_columns].drop_duplicates("ACCESSION_NUMBER"),
        on="ACCESSION_NUMBER", how="left", validate="many_to_one",
    )
    positions = positions.merge(
        registrant[registrant_columns].drop_duplicates("ACCESSION_NUMBER"),
        on="ACCESSION_NUMBER", how="left", validate="many_to_one",
    )
    positions = positions.merge(
        position_dates, on="ACCESSION_NUMBER", how="left", validate="many_to_one",
    )

    for col in nav_date_cols:
        if col in positions:
            positions[col] = pd.to_datetime(positions[col], errors="coerce")
    for col in ["BALANCE", "CURRENCY_VALUE", "EXCHANGE_RATE", "PERCENTAGE"]:
        if col in positions:
            positions[col] = pd.to_numeric(positions[col].replace("", pd.NA), errors="coerce")

    # Keep monthly fund returns at their own accession/month grain. The table's
    # MONTHLY_TOTAL_RETURN_ID distinguishes the up-to-three monthly observations.
    returns = monthly_returns.merge(
        position_dates, on="ACCESSION_NUMBER", how="left", validate="many_to_one",
    )
    # Retain fund Series and registrant identity at the monthly-return grain.
    # Both lookup tables are one row per accession, so these joins do not multiply returns.
    returns = returns.merge(
        info[series_columns].drop_duplicates("ACCESSION_NUMBER"),
        on="ACCESSION_NUMBER", how="left", validate="many_to_one",
    )
    returns = returns.merge(
        registrant[registrant_columns].drop_duplicates("ACCESSION_NUMBER"),
        on="ACCESSION_NUMBER", how="left", validate="many_to_one",
    )
    for col in returns.columns:
        if col.startswith("MONTHLY_TOTAL_RETURN") or col in {"MONTHLY_RETURN", "RETURN"}:
            returns[col] = pd.to_numeric(returns[col].replace("", pd.NA), errors="coerce")
    for col in nav_date_cols:
        if col in returns:
            returns[col] = pd.to_datetime(returns[col], errors="coerce")

    # Validate the economic grain before writing any curated output.
    if nav["ACCESSION_NUMBER"].duplicated().any():
        raise AssertionError("N-PORT fund accounting table is not one row per accession.")
    if positions.duplicated(["ACCESSION_NUMBER", "HOLDING_ID"]).any():
        raise AssertionError("N-PORT holdings join multiplied or duplicated a position.")
    if returns.duplicated(["ACCESSION_NUMBER", "MONTHLY_TOTAL_RETURN_ID"]).any():
        raise AssertionError("N-PORT monthly-return table contains duplicate accession/month keys.")

    parquet(nav, f"sec_fund_accounting_{q}.parquet")
    parquet(positions, f"sec_fund_holdings_{q}.parquet")
    parquet(returns, f"sec_fund_monthly_returns_{q}.parquet")
    return {
        "nport_quarter": q,
        "fund_reports": int(nav["ACCESSION_NUMBER"].nunique()),
        "holding_rows": int(len(positions)),
        "monthly_return_rows": int(len(returns)),
        "accounting_file": f"sec_fund_accounting_{q}.parquet",
        "holdings_file": f"sec_fund_holdings_{q}.parquet",
        "monthly_returns_file": f"sec_fund_monthly_returns_{q}.parquet",
    }

def pull_fund_reference(overwrite=False):
    path = download(SEC_SERIES, RAW/"sec_fund_series_class_2026.csv", sec=True, overwrite=overwrite)
    df = norm_cols(pd.read_csv(path, dtype=str, keep_default_na=False, low_memory=False))
    df["REFERENCE_SOURCE_FILE"] = path.name
    df["REFERENCE_DOWNLOADED_AT_UTC"] = datetime.now(timezone.utc).isoformat()
    parquet(df, "sec_fund_series_class.parquet")
    return {"fund_reference_rows": len(df), "file": "sec_fund_series_class.parquet"}

def lname(tag):
    return tag.rsplit("}", 1)[-1].upper()

def pull_treasury(start_year, end_year):
    records=[]
    for year in range(start_year, end_year+1):
        url=f"{TREASURY}?data=daily_treasury_yield_curve&field_tdr_date_value={year}"
        res=requests.get(url, headers=headers(), timeout=90); res.raise_for_status()
        root=ET.fromstring(res.content)
        for entry in root.iter():
            if lname(entry.tag)!="ENTRY": continue
            row={}
            for node in entry.iter():
                k=lname(node.tag)
                if k in {"NEW_DATE","DATE"}: row["OBSERVATION_DATE"]=node.text
                elif k.startswith("BC_"): row[k]=node.text
            if row.get("OBSERVATION_DATE"): records.append(row)
    if not records: raise RuntimeError("Treasury XML contained no observations.")
    wide=pd.DataFrame(records).drop_duplicates(subset=["OBSERVATION_DATE"])
    wide["OBSERVATION_DATE"]=pd.to_datetime(wide["OBSERVATION_DATE"], errors="coerce")
    long=wide.melt(id_vars=["OBSERVATION_DATE"], var_name="TENOR_CODE", value_name="YIELD_PCT")
    long["TENOR"]=long["TENOR_CODE"].str.replace("^BC_", "", regex=True)
    long["YIELD_PCT"]=pd.to_numeric(long["YIELD_PCT"].replace({"N/A":None,"":None}), errors="coerce")
    long=long.dropna(subset=["OBSERVATION_DATE","YIELD_PCT"]).sort_values(["OBSERVATION_DATE","TENOR"])
    parquet(long, "treasury_par_yield_curve.parquet")
    return {"treasury_rows":len(long), "treasury_dates":int(long.OBSERVATION_DATE.nunique()), "file":"treasury_par_yield_curve.parquet"}

def wb_rows(url):
    # World Bank API 在连续快速调用时偶发 400/429，简单退避重试可恢复（实测同 URL 稍后即 200）。
    last=None
    for attempt, wait_s in enumerate([0, 2, 5, 12]):
        if wait_s: time.sleep(wait_s)
        try:
            res=requests.get(url, headers=headers(), timeout=120)
            if res.status_code in (400, 429, 500, 502, 503, 504) and attempt < 3:
                last=requests.HTTPError(f"HTTP {res.status_code} for {url}"); continue
            res.raise_for_status()
            obj=res.json()
            return obj[1] if isinstance(obj,list) and len(obj)>1 and obj[1] else []
        except requests.RequestException as exc:
            last=exc
            if attempt >= 3: raise
    raise last

def pull_worldbank_esg(start_year,end_year):
    # Source 75 is the World Bank purpose-built ESG indicator collection.
    metadata=wb_rows(f"{WB}/source/75/indicator?format=json&per_page=1000")
    if not metadata: raise RuntimeError("World Bank ESG source 75 returned no indicator metadata.")
    out=[]; skipped=[]
    for i,item in enumerate(metadata,1):
        code=item.get("id")
        if not code: continue
        try:
            observations=wb_rows(f"{WB}/country/all/indicator/{code}?date={start_year}:{end_year}&format=json&per_page=20000")
        except Exception as exc:
            print(f"Skipped World Bank ESG indicator {code}: {type(exc).__name__}: {str(exc)[:200]}")
            skipped.append(code); continue
        for r in observations:
            if r.get("value") is None: continue
            out.append({"COUNTRY_CODE":r.get("countryiso3code"),"COUNTRY_NAME":(r.get("country") or {}).get("value"),
                        "INDICATOR_CODE":code,"INDICATOR_NAME":(r.get("indicator") or {}).get("value"),
                        "OBSERVATION_YEAR":int(r["date"]) if str(r.get("date","")).isdigit() else None,
                        "OBSERVATION_VALUE":r.get("value"),"WORLD_BANK_SOURCE_ID":75,"PILLAR":"ESG_SOURCE_75"})
        if i % 10 == 0: print(f"  World Bank ESG indicators: {i}/{len(metadata)}")
    # Worldwide Governance Indicators are separate source 3 series.
    for code in ["CC.EST","GE.EST","PV.EST","RL.EST","RQ.EST","VA.EST"]:
        try:
            observations=wb_rows(f"{WB}/country/all/indicator/{code}?source=3&date={start_year}:{end_year}&format=json&per_page=20000")
        except Exception as exc:
            print(f"Skipped World Bank WGI indicator {code}: {type(exc).__name__}: {str(exc)[:200]}")
            skipped.append(code); continue
        for r in observations:
            if r.get("value") is None: continue
            out.append({"COUNTRY_CODE":r.get("countryiso3code"),"COUNTRY_NAME":(r.get("country") or {}).get("value"),
                        "INDICATOR_CODE":code,"INDICATOR_NAME":(r.get("indicator") or {}).get("value"),
                        "OBSERVATION_YEAR":int(r["date"]) if str(r.get("date","")).isdigit() else None,
                        "OBSERVATION_VALUE":r.get("value"),"WORLD_BANK_SOURCE_ID":3,"PILLAR":"GOVERNANCE_WGI"})
    df=pd.DataFrame(out)
    if df.empty: raise RuntimeError("World Bank ESG returned no observations.")
    df["OBSERVATION_YEAR"]=pd.to_numeric(df["OBSERVATION_YEAR"], errors="coerce").astype("Int64")
    df["OBSERVATION_VALUE"]=pd.to_numeric(df["OBSERVATION_VALUE"], errors="coerce")
    parquet(df,"worldbank_esg_indicators.parquet")
    return {"esg_rows":len(df),"indicators":int(df.INDICATOR_CODE.nunique()),"countries":int(df.COUNTRY_CODE.nunique()),"file":"worldbank_esg_indicators.parquet","skipped_indicators":skipped}

def pull_epa(overwrite=False):
    summary_zip=download(EPA_SUMMARY,RAW/"epa_ghgrp_2023_summary.zip",overwrite=overwrite)
    parent=download(EPA_PARENT,RAW/"epa_ghgrp_parent_companies.xlsb",overwrite=overwrite)
    extracted=[]
    with zipfile.ZipFile(summary_zip) as zf:
        for member in zf.namelist():
            ext=Path(member).suffix.lower()
            if ext not in {".xlsx",".xls",".xlsb"} or Path(member).name.startswith("~$"): continue
            try:
                from io import BytesIO
                engine="pyxlsb" if ext==".xlsb" else None
                sheets=pd.read_excel(BytesIO(zf.read(member)),sheet_name=None,dtype=str,engine=engine)
                for name,df in sheets.items():
                    if df.empty: continue
                    df=norm_cols(df); df["SOURCE_FILE"]=Path(member).name; df["SOURCE_SHEET"]=str(name)
                    slug=re.sub(r"[^a-z0-9]+","_",f"{Path(member).stem}_{name}".lower()).strip("_")
                    parquet(df,f"epa_ghgrp_{slug}.parquet")
                    extracted.append({"file":member,"sheet":name,"rows":len(df)})
            except Exception as exc:
                print(f"Skipped EPA workbook {member}: {type(exc).__name__}: {str(exc)[:250]}")
    parent_rows=0
    try:
        parent_df=norm_cols(pd.read_excel(parent,dtype=str,engine="pyxlsb"))
        parquet(parent_df,"epa_ghgrp_facility_parent_company.parquet")
        parent_rows=len(parent_df)
    except Exception as exc:
        print("Parent-company XLSB retained under raw but not normalized:",type(exc).__name__,str(exc)[:250])
    return {"epa_workbooks":extracted,"facility_parent_rows":parent_rows,
            "note":"GHGRP is facility-reported emissions, not a comprehensive corporate ESG rating."}

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start-year",type=int,default=2023,
                   help="Start year for World Bank ESG/WGI observations.")
    p.add_argument("--treasury-start-year",type=int,default=1990,
                   help="Start year for Treasury daily par-yield curves (published from 1990).")
    p.add_argument("--end-year",type=int,default=datetime.now().year)
    p.add_argument("--nport-quarter",default="latest")
    p.add_argument("--skip-nport",action="store_true")
    p.add_argument("--skip-epa",action="store_true")
    p.add_argument("--overwrite",action="store_true")
    a=p.parse_args()
    if a.treasury_start_year > a.end_year:
        p.error("--treasury-start-year must not exceed --end-year")
    if a.start_year > a.end_year:
        p.error("--start-year must not exceed --end-year")
    RAW.mkdir(parents=True,exist_ok=True); CURATED.mkdir(parents=True,exist_ok=True)
    result={"generated_at_utc":datetime.now(timezone.utc).isoformat(),"downloads":[]}
    result["downloads"].append(pull_fund_reference(a.overwrite))
    result["downloads"].append(pull_worldbank_esg(a.start_year,a.end_year))
    result["downloads"].append(pull_treasury(a.treasury_start_year,a.end_year))
    if not a.skip_epa: result["downloads"].append(pull_epa(a.overwrite))
    if not a.skip_nport: result["downloads"].append(pull_nport(a.nport_quarter,a.overwrite))
    files=[]
    for path in sorted(RAW.glob("*"))+sorted(CURATED.glob("*.parquet")):
        if path.is_file(): files.append({"path":str(path.relative_to(ROOT)),"bytes":path.stat().st_size,"sha256":digest(path)})
    result["files"]=files
    target=CURATED/"open_financial_data_manifest.json"
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
    print(json.dumps(result["downloads"],ensure_ascii=False,indent=2,default=str))
    print("Manifest:",target)

if __name__=="__main__": main()
