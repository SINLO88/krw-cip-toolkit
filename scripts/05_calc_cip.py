#!/usr/bin/env python3
"""05_calc_cip.py
ECOS·FRED·KRX·SMBS CSV들을 읽어 CIP deviation 시계열을 계산.

CIP deviation (annualized, bp):
  ε = (r_KRW - r_USD) - Forward Premium
  Forward Premium = (F/S - 1) * (360/t_days)

3개월(91일) 기준 ε_3M을 1차 산출.
1년/3년/5년은 데이터 가용 시 추가 산출.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd


def load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date")
    return df


def calc_forward_premium(F: pd.Series, S: pd.Series, t_days: int) -> pd.Series:
    """(F/S - 1) * 360/t_days. 결과 단위: 연율 소수 (0.02 = 2%)."""
    return (F / S - 1.0) * (360.0 / t_days)


def calc_cip_deviation(
    r_krw: pd.Series, r_usd: pd.Series,
    F: pd.Series | None, S: pd.Series | None, t_days: int,
) -> pd.DataFrame:
    """ε = (r_KRW - r_USD) - FP. 모두 % 단위. 결과는 bp."""
    df = pd.DataFrame({"r_KRW": r_krw, "r_USD": r_usd})
    if F is not None and S is not None:
        fp = calc_forward_premium(F, S, t_days) * 100.0  # 0.02 → 2.0%
        df["FP"] = fp
    else:
        df["FP"] = np.nan
    # 금리 단위가 이미 % (ECOS·FRED 모두 %로 제공)
    df["rate_diff"] = df["r_KRW"] - df["r_USD"]
    df["epsilon_bp"] = (df["rate_diff"] - df["FP"]) * 100.0  # %p → bp
    return df


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--outdir", default="output")
    args = p.parse_args(argv)

    outdir = Path(args.outdir)
    if not outdir.exists():
        print(f"ERROR: {outdir} not found. Run collectors first.", file=sys.stderr)
        return 2

    ecos = load_csv(outdir / "ecos_rates.csv")
    fred = load_csv(outdir / "fred_rates.csv")
    krx_spot = load_csv(outdir / "krx_spot.csv")
    krx_fut  = load_csv(outdir / "krx_futures.csv")

    if ecos.empty or fred.empty:
        print("ERROR: missing required ECOS or FRED data.", file=sys.stderr)
        return 2

    df = ecos.join(fred, how="outer")
    if not krx_spot.empty:
        df = df.join(krx_spot, how="outer")
    if not krx_fut.empty:
        df = df.join(krx_fut, how="outer")

    # forward fill (영업일 차이 보정)
    df = df.sort_index().ffill()

    # 3M ε
    print("Calculating epsilon_3M...")
    S_col = "USDKRW_FRED" if "USDKRW_FRED" in df.columns else None
    F_col = "USDKRW_FUT_3M" if "USDKRW_FUT_3M" in df.columns else None
    F = df[F_col] if F_col else None
    S = df[S_col] if S_col else None

    res_3m = calc_cip_deviation(df["r_KRW_91D"], df["r_USD_3M"], F, S, 91)
    df["epsilon_3M_bp"] = res_3m["epsilon_bp"]
    df["FP_3M_pct"]     = res_3m["FP"]

    # 1Y ε (Treasury 1Y vs 국고 1Y, 360일)
    if "r_KRW_1Y" in df and "r_USD_1Y" in df:
        print("Calculating epsilon_1Y...")
        res_1y = calc_cip_deviation(df["r_KRW_1Y"], df["r_USD_1Y"], None, None, 360)
        df["epsilon_1Y_bp"] = res_1y["epsilon_bp"]
        df["rate_diff_1Y"]  = res_1y["rate_diff"]

    # 3Y ε
    if "r_KRW_3Y" in df and "r_USD_3Y" in df:
        print("Calculating epsilon_3Y...")
        res_3y = calc_cip_deviation(df["r_KRW_3Y"], df["r_USD_3Y"], None, None, 360 * 3)
        df["epsilon_3Y_bp"] = res_3y["epsilon_bp"]
        df["rate_diff_3Y"]  = res_3y["rate_diff"]

    out_csv = outdir / "cip_deviation_timeseries.csv"
    df.to_csv(out_csv, index_label="date")
    print(f"Saved {out_csv} ({len(df)} rows)")

    # 자동 분석 리포트
    md = []
    md.append("# CIP Deviation 분석 결과\n")
    md.append(f"- 기간: {df.index.min().date()} ~ {df.index.max().date()}")
    md.append(f"- 총 관측치: {len(df)} rows\n")

    md.append("## 통계 요약 (bp)\n")
    md.append("| 만기 | mean | median | min | max | latest |")
    md.append("|---|---|---|---|---|---|")
    for col in ["epsilon_3M_bp", "epsilon_1Y_bp", "epsilon_3Y_bp"]:
        if col in df:
            s = df[col].dropna()
            if len(s) > 0:
                latest = s.iloc[-1]
                md.append(
                    f"| {col} | {s.mean():.1f} | {s.median():.1f} | "
                    f"{s.min():.1f} | {s.max():.1f} | {latest:.1f} |"
                )

    md.append("\n## 해석\n")
    if "epsilon_3M_bp" in df:
        latest_3m = df["epsilon_3M_bp"].dropna().iloc[-1] if not df["epsilon_3M_bp"].dropna().empty else None
        if latest_3m is not None:
            md.append(f"- 최근 ε_3M = **{latest_3m:.1f} bp**")
            if latest_3m > 10:
                md.append("  - 시장이 KRW 약세 베팅 중 → thesis 강세 강한 알파")
            elif latest_3m > -20:
                md.append("  - 거의 중립 → thesis 알파 기회 양호")
            elif latest_3m > -50:
                md.append("  - 시장이 강세 일부 반영 → 알파 점진 약화")
            else:
                md.append("  - 강세 다 반영 → 추가 알파 제한적")

    (outdir / "cip_analysis.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Saved {outdir / 'cip_analysis.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
