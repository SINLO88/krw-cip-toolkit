#!/usr/bin/env python3
"""01_ecos_collector.py
한국은행 ECOS Open API에서 금리 시계열을 수집해 CSV로 저장.

수집 항목:
  - 통안채 91일물 (r_KRW_91D)
  - 국고채 1Y / 3Y / 5Y (r_KRW_1Y, r_KRW_3Y, r_KRW_5Y)
  - 기준금리

환경변수:
  ECOS_API_KEY  (필수)
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, List

import pandas as pd
import requests

ECOS_BASE = "http://ecos.bok.or.kr/api/StatisticSearch"

# 시장금리 일별 통계표: 817Y002
# 항목 코드는 ECOS 사이트에서 확인 (시기에 따라 변경 가능)
ITEMS = {
    "r_KRW_91D":  ("817Y002", "010195000"),  # 통안채 91일물
    "r_KRW_1Y":   ("817Y002", "010190000"),  # 국고채 1년
    "r_KRW_3Y":   ("817Y002", "010200000"),  # 국고채 3년
    "r_KRW_5Y":   ("817Y002", "010210000"),  # 국고채 5년
    "r_KRW_BASE": ("722Y001", "0101000"),    # 기준금리
}


def fetch_ecos_series(
    api_key: str, stat_code: str, item_code: str,
    start: str, end: str, freq: str = "D",
) -> pd.DataFrame:
    """단일 시계열 조회."""
    start_c = start.replace("-", "")
    end_c   = end.replace("-", "")
    url = (
        f"{ECOS_BASE}/{api_key}/json/kr/1/10000/"
        f"{stat_code}/{freq}/{start_c}/{end_c}/{item_code}"
    )
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    js = r.json()
    if "StatisticSearch" not in js:
        # 에러 응답
        err = js.get("RESULT", {}).get("MESSAGE", str(js)[:300])
        raise RuntimeError(f"ECOS error ({stat_code}/{item_code}): {err}")
    rows = js["StatisticSearch"]["row"]
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["date"]  = pd.to_datetime(df["TIME"], format="%Y%m%d", errors="coerce")
    df["value"] = pd.to_numeric(df["DATA_VALUE"], errors="coerce")
    return df[["date", "value"]].dropna().sort_values("date").reset_index(drop=True)


def collect(api_key: str, start: str, end: str, items: Dict[str, tuple]) -> pd.DataFrame:
    out: pd.DataFrame | None = None
    for name, (stat, item) in items.items():
        print(f"  ECOS {name} ({stat}/{item})...", end=" ", flush=True)
        try:
            df = fetch_ecos_series(api_key, stat, item, start, end, "D")
            print(f"{len(df)} rows")
        except Exception as e:
            print(f"FAILED ({e})")
            continue
        if df.empty:
            continue
        df = df.rename(columns={"value": name}).set_index("date")
        out = df if out is None else out.join(df, how="outer")
    if out is None:
        return pd.DataFrame()
    return out.sort_index()


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end",   required=True, help="YYYY-MM-DD")
    p.add_argument("--outdir", default="output")
    p.add_argument("--api-key", default=os.environ.get("ECOS_API_KEY"))
    args = p.parse_args(argv)

    if not args.api_key:
        print("ERROR: ECOS_API_KEY not set. Get one at https://ecos.bok.or.kr/api/", file=sys.stderr)
        return 2

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"ECOS: {args.start} ~ {args.end}")
    df = collect(args.api_key, args.start, args.end, ITEMS)

    if df.empty:
        print("WARN: no data fetched.", file=sys.stderr)
        return 1

    out = outdir / "ecos_rates.csv"
    df.to_csv(out, index_label="date")
    print(f"Saved {out} ({len(df)} rows, {df.shape[1]} cols)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
