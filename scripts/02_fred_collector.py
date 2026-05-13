#!/usr/bin/env python3
"""02_fred_collector.py
FRED Open API에서 미국 금리 시계열 수집.

수집 항목:
  - SOFR90DAYAVG (r_USD_3M, Term SOFR 3M 근사)
  - DGS1 / DGS3 / DGS5  (r_USD_1Y/3Y/5Y, Treasury Constant Maturity)
  - DEXKOUS (USD/KRW 환율, 백업용)
  - FEDFUNDS (정책금리)

환경변수:
  FRED_API_KEY  (필수)
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import List

import pandas as pd

try:
    from fredapi import Fred
except ImportError:
    print("ERROR: fredapi not installed. Run: pip install fredapi", file=sys.stderr)
    sys.exit(2)


SERIES = {
    "r_USD_3M":   "SOFR90DAYAVG",  # 3M average of SOFR (Term SOFR 근사)
    "r_USD_1Y":   "DGS1",
    "r_USD_3Y":   "DGS3",
    "r_USD_5Y":   "DGS5",
    "USDKRW_FRED": "DEXKOUS",
    "r_USD_FFR":  "FEDFUNDS",
}


def collect(api_key: str, start: str, end: str) -> pd.DataFrame:
    fred = Fred(api_key=api_key)
    out: pd.DataFrame | None = None
    for name, sid in SERIES.items():
        print(f"  FRED {name} ({sid})...", end=" ", flush=True)
        try:
            s = fred.get_series(sid, observation_start=start, observation_end=end)
            s = s.dropna()
            print(f"{len(s)} rows")
        except Exception as e:
            print(f"FAILED ({e})")
            continue
        if s.empty:
            continue
        df = s.rename(name).to_frame()
        df.index = pd.to_datetime(df.index)
        df.index.name = "date"
        out = df if out is None else out.join(df, how="outer")
    if out is None:
        return pd.DataFrame()
    return out.sort_index()


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end",   required=True, help="YYYY-MM-DD")
    p.add_argument("--outdir", default="output")
    p.add_argument("--api-key", default=os.environ.get("FRED_API_KEY"))
    args = p.parse_args(argv)

    if not args.api_key:
        print("ERROR: FRED_API_KEY not set. Get one at https://fred.stlouisfed.org/docs/api/", file=sys.stderr)
        return 2

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"FRED: {args.start} ~ {args.end}")
    df = collect(args.api_key, args.start, args.end)

    if df.empty:
        print("WARN: no data fetched.", file=sys.stderr)
        return 1

    out = outdir / "fred_rates.csv"
    df.to_csv(out, index_label="date")
    print(f"Saved {out} ({len(df)} rows, {df.shape[1]} cols)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
