#!/usr/bin/env python3
"""CIP Deviation 계산.

ε = (r_KRW − r_USD) · T − (F − S) / S

입력: output/ecos_rates.parquet, output/fred_rates.parquet,
      output/smbs_fx.parquet (없으면 output/krx_usdkrw_futures.parquet fallback)
출력: output/cip_deviation.parquet (+ .csv)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "output"

TENORS_YEARS = {"1M": 1/12, "3M": 0.25, "6M": 0.5, "1Y": 1.0}

# 테너별 r_KRW / r_USD 매핑 (column 이름)
TENOR_KRW = {
    "1M": "koribor_1m",
    "3M": "koribor_3m",
    "6M": "koribor_6m",
    "1Y": "irs_1y",
}
TENOR_USD = {
    "1M": "sofr_30d_avg",  # 1개월 근사
    "3M": "treasury_3m",
    "6M": "treasury_3m",   # FRED 6m 없음 — 보간 대안 필요
    "1Y": "treasury_1y",
}


def load(name: str) -> pd.DataFrame:
    p = OUTDIR / name
    if not p.exists():
        return pd.DataFrame()
    return pd.read_parquet(p)


def get_forward(tenor: str, smbs: pd.DataFrame, krx: pd.DataFrame, dates: pd.Index) -> pd.Series:
    """SMBS NDF 우선, 실패 시 KRX 분기 forward 보간."""
    # SMBS NDF: 페이지 구조에 따라 컬럼명 다양 — heuristic 매칭.
    if not smbs.empty and "table" in smbs.columns:
        ndf = smbs[smbs["table"] == "ndf"]
        if not ndf.empty:
            for col in ndf.columns:
                if tenor.lower() in str(col).lower() or tenor.upper() in str(col).upper():
                    s = pd.to_numeric(ndf.set_index("date")[col], errors="coerce")
                    return s.reindex(dates).interpolate()
    # KRX 분기 forward (단순화: 분기물 종가 평균 사용)
    if not krx.empty and "close" in krx.columns:
        per_day = krx.groupby("date")["close"].mean()
        per_day.index = pd.to_datetime(per_day.index)
        return per_day.reindex(dates).interpolate()
    return pd.Series(index=dates, dtype="float64")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--tenors", default="1M,3M,1Y")
    p.add_argument("--out", default=str(OUTDIR / "cip_deviation.parquet"))
    args = p.parse_args()

    ecos = load("ecos_rates.parquet")
    fred = load("fred_rates.parquet")
    smbs = load("smbs_fx.parquet")
    krx  = load("krx_usdkrw_futures.parquet")

    if ecos.empty or fred.empty:
        print("[ERR] ecos / fred 데이터 필요 (01_ + 02_ collector 먼저 실행)", file=sys.stderr)
        return 2

    # 공통 날짜 (영업일 교집합)
    common = ecos.index.intersection(fred.index)
    if common.empty:
        print("[ERR] 공통 날짜 0건", file=sys.stderr)
        return 2

    spot = ecos.loc[common, "usdkrw_spot"] if "usdkrw_spot" in ecos.columns else None
    if spot is None:
        print("[ERR] usdkrw_spot 없음 (ECOS)", file=sys.stderr)
        return 2

    out = pd.DataFrame(index=common)
    out["spot"] = spot

    for tenor in args.tenors.split(","):
        tenor = tenor.strip()
        T = TENORS_YEARS.get(tenor)
        if T is None:
            print(f"[skip] unknown tenor {tenor}")
            continue
        kcol = TENOR_KRW.get(tenor)
        ucol = TENOR_USD.get(tenor)
        if kcol not in ecos.columns or ucol not in fred.columns:
            print(f"[skip] {tenor}: missing {kcol} or {ucol}")
            continue
        r_krw = ecos.loc[common, kcol].astype(float) / 100.0
        r_usd_raw = fred.loc[common, ucol].astype(float) / 100.0
        # SOFR ACT/360 → ACT/365 환산 (OIS only)
        r_usd = r_usd_raw * (365.0 / 360.0) if "sofr" in ucol else r_usd_raw
        fwd = get_forward(tenor, smbs, krx, common)
        eps = (r_krw - r_usd) * T - (fwd - spot) / spot
        out[f"r_krw_{tenor}"] = r_krw
        out[f"r_usd_{tenor}"] = r_usd
        out[f"fwd_{tenor}"] = fwd
        out[f"cip_dev_{tenor}_bp"] = eps * 10000.0  # bp 단위
        print(f"[ok] {tenor}: ε 평균 = {eps.mean()*10000:.2f}bp, 마지막 = {eps.iloc[-1]*10000:.2f}bp")

    out.to_parquet(args.out)
    out.to_csv(str(Path(args.out).with_suffix(".csv")))
    print(f"[done] {args.out} ({len(out)} dates)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
