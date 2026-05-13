#!/usr/bin/env python3
"""03_krx_collector.py
KRX에서 USD/KRW 현물·선물 시계열을 수집.

pykrx 또는 KRX OpenAPI/HTML 페이지에서:
  - USD/KRW 현물 (매매기준율 대용)
  - 미국달러선물 분기물 가격 (USDQ-26-03, USDQ-26-06 ...)

NB. KRX는 별도 API 키 없이 pykrx 라이브러리 사용 가능.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List

import pandas as pd

try:
    from pykrx import stock
    PYKRX_OK = True
except ImportError:
    PYKRX_OK = False


def fetch_spot(start: str, end: str) -> pd.DataFrame:
    """USD/KRW 현물 (FRED 백업이 더 안정적이지만 KRX 매매기준율을 우선)."""
    if not PYKRX_OK:
        return pd.DataFrame()
    try:
        # pykrx는 직접 USD/KRW 현물 함수가 없음 → ECOS 또는 FRED에서 수집
        # 여기서는 placeholder. 실제는 05_calc_cip.py에서 다른 소스의 spot을 join
        return pd.DataFrame()
    except Exception as e:
        print(f"  KRX spot FAILED: {e}", file=sys.stderr)
        return pd.DataFrame()


def fetch_usd_futures(start: str, end: str) -> pd.DataFrame:
    """KRX 미국달러선물 분기물 가격.

    pykrx에 직접 통화선물 API는 없으므로 KRX OpenAPI 또는
    데이터·파생상품 사이트 직접 크롤링이 필요.
    환경에 따라 추가 라이브러리(예: pykrx-derivatives)나
    별도 사이트 스크래퍼 작성이 필요할 수 있음.
    """
    print("  KRX futures: 직접 KRX 데이터·파생상품 정보시스템에서 수집 권장")
    print("  https://data.krx.co.kr/contents/MDC/MDI/mdiLoader/index.cmd?menuId=MDC0201020401")
    return pd.DataFrame()


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end",   required=True, help="YYYY-MM-DD")
    p.add_argument("--outdir", default="output")
    args = p.parse_args(argv)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"KRX: {args.start} ~ {args.end}")
    if not PYKRX_OK:
        print("  pykrx not installed. Run: pip install pykrx", file=sys.stderr)
        # 계속 진행 (선물은 별도 처리 가능)

    print("[1/2] USD/KRW spot...")
    spot = fetch_spot(args.start, args.end)
    if not spot.empty:
        spot.to_csv(outdir / "krx_spot.csv", index_label="date")
        print(f"  Saved krx_spot.csv ({len(spot)} rows)")

    print("[2/2] USD futures (quarterly)...")
    fut = fetch_usd_futures(args.start, args.end)
    if not fut.empty:
        fut.to_csv(outdir / "krx_futures.csv", index_label="date")
        print(f"  Saved krx_futures.csv ({len(fut)} rows)")
    else:
        print("  No futures data collected. See docstring for manual collection.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
