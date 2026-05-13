#!/usr/bin/env bash
# krw-cip-toolkit: full pipeline
# Usage: bash run_all.sh START_DATE END_DATE
#   e.g. bash run_all.sh 2024-01-01 2026-05-13

set -euo pipefail

START="${1:-2024-01-01}"
END="${2:-$(date +%Y-%m-%d)}"
OUTDIR="${OUTPUT_DIR:-./output}"

# Load .env if present
if [ -f .env ]; then
  set -a
  # shellcheck source=/dev/null
  source .env
  set +a
fi

mkdir -p "$OUTDIR"

echo "=============================================="
echo " krw-cip-toolkit pipeline"
echo "  START : $START"
echo "  END   : $END"
echo "  OUT   : $OUTDIR"
echo "=============================================="

PYTHON="${PYTHON:-python3}"

echo
echo "[1/6] ECOS collector (Korean rates)..."
$PYTHON scripts/01_ecos_collector.py --start "$START" --end "$END" --outdir "$OUTDIR"

echo
echo "[2/6] FRED collector (US rates)..."
$PYTHON scripts/02_fred_collector.py --start "$START" --end "$END" --outdir "$OUTDIR"

echo
echo "[3/6] KRX collector (USD futures, spot)..."
$PYTHON scripts/03_krx_collector.py --start "$START" --end "$END" --outdir "$OUTDIR"

echo
echo "[4/6] SMBS collector (NDF / CRS / IRS)..."
$PYTHON scripts/04_smbs_collector.py --start "$START" --end "$END" --outdir "$OUTDIR" || \
  echo "  SMBS scraper failed (site structure may have changed). Continuing without SMBS."

echo
echo "[5/6] Calculate CIP deviation..."
$PYTHON scripts/05_calc_cip.py --outdir "$OUTDIR"

echo
echo "[6/6] Plot time series..."
$PYTHON scripts/06_plot_timeseries.py --outdir "$OUTDIR"

echo
echo "=============================================="
echo " Done. Outputs:"
ls -la "$OUTDIR" | grep -E "\.(csv|png|md)$" || true
echo "=============================================="
