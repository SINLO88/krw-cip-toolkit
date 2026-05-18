#!/usr/bin/env python3
"""KRX 미국달러선물 (USD/KRW Futures) collector — 분기물 종가·만기·OI.

우선순위:
 1) pykrx 패키지 (안정) — 설치되어 있으면 사용
 2) data.krx.co.kr 직접 POST (백업)

사용: python scripts/03_krx_collector.py --start 2024-01-01
출력: output/krx_usdkrw_futures.parquet
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "output"
OUTDIR.mkdir(exist_ok=True)

KRX_URL = "http://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Referer": "http://data.krx.co.kr/contents/MDC/MDI/mdiLoader/index.cmd",
    "X-Requested-With": "XMLHttpRequest",
}


def try_pykrx(start: str, end: str) -> pd.DataFrame | None:
    try:
        from pykrx import derivatives as der
    except ImportError:
        return None
    # pykrx: USD 선물 = "USD"
    s, e = start.replace("-", ""), end.replace("-", "")
    try:
        df = der.get_derivative_ohlcv_by_date(s, e, "USD")
        if df is None or df.empty:
            return None
        df = df.reset_index().rename(columns={
            "날짜": "date", "시가": "open", "고가": "high",
            "저가": "low", "종가": "close", "거래량": "volume", "미결제약정": "oi",
        })
        df["date"] = pd.to_datetime(df["date"])
        df["source"] = "pykrx"
        return df
    except Exception as ex:
        print(f"[WARN] pykrx 실패: {ex}", file=sys.stderr)
        return None


def fetch_krx_direct(d: date) -> pd.DataFrame:
    """단일 영업일의 USD 분기물 가격 (KRX 정보데이터시스템)."""
    payload = {
        "bld": "dbms/MDC/STAT/standard/MDCSTAT12501",
        "prodId": "KRDRVFUUSD",   # USD futures product code
        "trdDd": d.strftime("%Y%m%d"),
        "money": "1",
        "csvxls_isNo": "false",
    }
    r = requests.post(KRX_URL, data=payload, headers=HEADERS, timeout=20)
    r.raise_for_status()
    js = r.json()
    rows = js.get("output", [])
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(d)
    df["source"] = "krx_http"
    return df


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2024-01-01")
    p.add_argument("--end", default=date.today().isoformat())
    p.add_argument("--out", default=str(OUTDIR / "krx_usdkrw_futures.parquet"))
    p.add_argument("--sleep", type=float, default=0.3)
    args = p.parse_args()

    # 1) pykrx 시도
    df = try_pykrx(args.start, args.end)
    if df is not None and not df.empty:
        df.to_parquet(args.out)
        df.to_csv(str(Path(args.out).with_suffix(".csv")), index=False)
        print(f"[done/pykrx] {args.out} ({len(df)} rows)")
        return 0

    # 2) 직접 호출 (영업일 루프)
    print("[info] pykrx 미설치/실패 → KRX HTTP fallback", file=sys.stderr)
    start = date.fromisoformat(args.start)
    end = date.fromisoformat(args.end)
    cur = start
    frames = []
    while cur <= end:
        if cur.weekday() < 5:  # 월-금
            try:
                f = fetch_krx_direct(cur)
                if not f.empty:
                    frames.append(f)
                    print(f"[ok] {cur}: {len(f)} contracts")
            except Exception as ex:
                print(f"[WARN] {cur}: {ex}", file=sys.stderr)
            time.sleep(args.sleep)
        cur += timedelta(days=1)

    if not frames:
        print("[ERR] 수집 0건", file=sys.stderr)
        return 1
    out = pd.concat(frames, ignore_index=True)
    out.to_parquet(args.out)
    out.to_csv(str(Path(args.out).with_suffix(".csv")), index=False)
    print(f"[done/krx_http] {args.out} ({len(out)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
