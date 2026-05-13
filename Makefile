.PHONY: install all collect calc plot clean lint help

PYTHON := python3
START   ?= 2024-01-01
END     ?= $(shell date +%Y-%m-%d)
OUTDIR  ?= output

help:
	@echo "krw-cip-toolkit make targets:"
	@echo "  install   - Install Python dependencies"
	@echo "  all       - Run full pipeline (START=YYYY-MM-DD END=YYYY-MM-DD)"
	@echo "  collect   - Run data collectors only"
	@echo "  calc      - Run CIP calculation only"
	@echo "  plot      - Render charts only"
	@echo "  clean     - Remove output/"
	@echo "  lint      - Python syntax check"
	@echo ""
	@echo "  Defaults: START=$(START) END=$(END)"

install:
	$(PYTHON) -m pip install -r requirements.txt

all:
	bash run_all.sh $(START) $(END)

collect:
	$(PYTHON) scripts/01_ecos_collector.py --start $(START) --end $(END) --outdir $(OUTDIR)
	$(PYTHON) scripts/02_fred_collector.py --start $(START) --end $(END) --outdir $(OUTDIR)
	$(PYTHON) scripts/03_krx_collector.py  --start $(START) --end $(END) --outdir $(OUTDIR)
	$(PYTHON) scripts/04_smbs_collector.py --start $(START) --end $(END) --outdir $(OUTDIR)

calc:
	$(PYTHON) scripts/05_calc_cip.py --outdir $(OUTDIR)

plot:
	$(PYTHON) scripts/06_plot_timeseries.py --outdir $(OUTDIR)

clean:
	rm -rf $(OUTDIR)

lint:
	$(PYTHON) -m py_compile scripts/*.py
	@echo "Syntax OK"
