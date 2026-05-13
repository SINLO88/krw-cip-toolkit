#!/usr/bin/env python3
"""06_plot_timeseries.py
CIP deviation 시계열 차트 생성.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


def plot_epsilon(df: pd.DataFrame, out_path: Path) -> None:
    cols = [c for c in ["epsilon_3M_bp", "epsilon_1Y_bp", "epsilon_3Y_bp"] if c in df.columns]
    if not cols:
        print("ERROR: no epsilon columns to plot.", file=sys.stderr)
        return

    fig, ax = plt.subplots(figsize=(12, 6))
    for c in cols:
        s = df[c].dropna()
        ax.plot(s.index, s.values, label=c, linewidth=1.3)

    # 해석 기준선
    ax.axhline(y=0,   color="black", linewidth=0.8, linestyle="-")
    ax.axhline(y=10,  color="green", linewidth=0.5, linestyle="--", alpha=0.5)
    ax.axhline(y=-20, color="orange", linewidth=0.5, linestyle="--", alpha=0.5)
    ax.axhline(y=-50, color="red",   linewidth=0.5, linestyle="--", alpha=0.5)

    ax.set_title("USD/KRW CIP Deviation (epsilon, bp)")
    ax.set_xlabel("Date")
    ax.set_ylabel("epsilon (bp)")
    ax.legend(loc="best")
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    print(f"Saved {out_path}")


def plot_rates(df: pd.DataFrame, out_path: Path) -> None:
    cols = [c for c in ["r_KRW_91D", "r_USD_3M", "r_KRW_3Y", "r_USD_3Y"] if c in df.columns]
    if not cols:
        return
    fig, ax = plt.subplots(figsize=(12, 5))
    for c in cols:
        s = df[c].dropna()
        ax.plot(s.index, s.values, label=c, linewidth=1.2)
    ax.set_title("KRW vs USD interest rates")
    ax.set_xlabel("Date")
    ax.set_ylabel("Rate (%)")
    ax.legend(loc="best")
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    print(f"Saved {out_path}")


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--outdir", default="output")
    args = p.parse_args(argv)

    outdir = Path(args.outdir)
    src = outdir / "cip_deviation_timeseries.csv"
    if not src.exists():
        print(f"ERROR: {src} not found. Run 05_calc_cip.py first.", file=sys.stderr)
        return 2

    df = pd.read_csv(src, parse_dates=["date"]).set_index("date")
    plot_epsilon(df, outdir / "cip_deviation.png")
    plot_rates(df, outdir / "interest_rates.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
