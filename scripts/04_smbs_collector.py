#!/usr/bin/env python3
"""04_smbs_collector.py
서울외국환중개(SMBS)에서 NDF / CRS / IRS 호가 수집.

URLs:
  - 매매기준율: https://www.smbs.biz/ExRate/StdExRate.jsp
  - NDF      : https://www.smbs.biz/ExRate/RecentExRate.jsp
  - CRS      : https://www.smbs.biz/CRS/CrsListN.jsp
  - IRS      : https://www.smbs.biz/IRS/IrsListN.jsp

주의: 사이트 구조가 변경되면 selector 갱신 필요.
실패해도 파이프라인 계속 진행 (KRX/FRED 백업으로 대체).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

import pandas as pd
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; krw-cip-toolkit/1.0)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
}

URL_NDF  = "https://www.smbs.biz/ExRate/RecentExRate.jsp"
URL_CRS  = "https://www.smbs.biz/CRS/CrsListN.jsp"
URL_IRS  = "https://www.smbs.biz/IRS/IrsListN.jsp"


def fetch(url: str) -> BeautifulSoup | None:
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
        return BeautifulSoup(r.content, "lxml")
    except Exception as e:
        print(f"  SMBS fetch FAILED ({url}): {e}", file=sys.stderr)
        return None


def parse_table(soup: BeautifulSoup) -> pd.DataFrame:
    """첫 번째 데이터 테이블을 DataFrame으로 변환. 사이트 구조 변경 시 selector 수정."""
    if soup is None:
        return pd.DataFrame()
    table = soup.find("table")
    if table is None:
        return pd.DataFrame()
    try:
        return pd.read_html(str(table))[0]
    except Exception as e:
        print(f"  parse_table FAILED: {e}", file=sys.stderr)
        return pd.DataFrame()


def collect_ndf() -> pd.DataFrame:
    print("  SMBS NDF...", end=" ", flush=True)
    df = parse_table(fetch(URL_NDF))
    print(f"{len(df)} rows" if not df.empty else "EMPTY")
    return df


def collect_crs() -> pd.DataFrame:
    print("  SMBS CRS...", end=" ", flush=True)
    df = parse_table(fetch(URL_CRS))
    print(f"{len(df)} rows" if not df.empty else "EMPTY")
    return df


def collect_irs() -> pd.DataFrame:
    print("  SMBS IRS...", end=" ", flush=True)
    df = parse_table(fetch(URL_IRS))
    print(f"{len(df)} rows" if not df.empty else "EMPTY")
    return df


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end",   required=True, help="YYYY-MM-DD")
    p.add_argument("--outdir", default="output")
    args = p.parse_args(argv)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"SMBS: {args.start} ~ {args.end} (호가는 당일치만, 시계열은 매일 실행 누적)")

    ndf = collect_ndf()
    crs = collect_crs()
    irs = collect_irs()

    saved = 0
    if not ndf.empty:
        ndf.to_csv(outdir / "smbs_ndf.csv", index=False)
        saved += 1
    if not crs.empty:
        crs.to_csv(outdir / "smbs_crs.csv", index=False)
        saved += 1
    if not irs.empty:
        irs.to_csv(outdir / "smbs_irs.csv", index=False)
        saved += 1
    print(f"Saved {saved} SMBS files to {outdir}/")
    return 0 if saved > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
