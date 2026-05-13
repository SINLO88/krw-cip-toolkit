# krw-cip-toolkit

[![CI](https://github.com/SINLO88/-turerichbot/actions/workflows/ci.yml/badge.svg?branch=krw-cip-toolkit)](https://github.com/SINLO88/-turerichbot/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)

USD/KRW Covered Interest Parity (CIP) deviation 실측 toolkit.
한국은행 ECOS, FRED, KRX, 서울외국환중개(SMBS) 데이터를 수집해 CIP deviation 시계열을 산출합니다.

## CIP 공식

```
CIP deviation (ε) = (r_KRW − r_USD) − Forward Premium
Forward Premium    = (F − S) / S    (KRW per USD 기준이면 부호 반대)
```

- `r_KRW`: 통안채 91일물 (ECOS) / 국고채 1Y·3Y·5Y
- `r_USD`: 3M Term SOFR (FRED) / Treasury 1Y·3Y·5Y
- `F`: KRX 미국달러선물 분기물 또는 SMBS NDF
- `S`: USD/KRW 현물

## ε 해석 기준

| ε 범위 | 시장 상태 | Thesis 함의 |
|---|---|---|
| ε < -20bp | 시장이 이미 강한 원화 강세 반영 | 알파 기회 제한적 |
| ε ≈ 0 | 방향성 기대 미반영 | Thesis 알파 기회 큼 |
| ε > 0 | 시장이 원화 약세 베팅 | 역발상 기회 - 강한 알파 |

## 빠른 시작

```bash
# 1. API 키 발급 (둘 다 무료, 5분)
#    - ECOS: https://ecos.bok.or.kr/api/#/AuthKey
#    - FRED: https://fred.stlouisfed.org/docs/api/api_key.html

# 2. 환경 설정
cp .env.example .env
# .env 파일 열어서 ECOS_API_KEY, FRED_API_KEY 입력

# 3. 의존성 설치
pip install -r requirements.txt

# 4. 실행 (시작일·종료일)
bash run_all.sh 2024-01-01 2026-05-13
```

산출물 → `output/`:
- `cip_deviation_timeseries.csv` 일별 ε 시계열
- `cip_deviation.png` 차트
- `cip_analysis.md` 자동 분석 리포트

## Make 명령어

```bash
make install      # 의존성 설치
make all          # 전체 파이프라인 (오늘까지)
make collect      # 데이터 수집만
make calc         # 계산만
make plot         # 차트만
make clean        # output/ 비우기
make lint         # 문법 검사
```

## 폴더 구조

```
.
├── scripts/
│   ├── 01_ecos_collector.py    한국 금리 (통안채, 국고채)
│   ├── 02_fred_collector.py    미국 금리 (SOFR, Treasury)
│   ├── 03_krx_collector.py     KRX 미국달러선물 분기물
│   ├── 04_smbs_collector.py    서울외국환중개 NDF/CRS/IRS
│   ├── 05_calc_cip.py          CIP deviation 계산
│   └── 06_plot_timeseries.py   시계열 차트
├── docs/
│   ├── data_sources.md         11개 변수 데이터 소스 매핑
│   ├── methodology.md          CIP 이론·해석·caveats
│   └── github_upload_guide.ko.md
├── .github/
│   ├── ISSUE_TEMPLATE/bug_report.md
│   └── workflows/ci.yml        Python 3.9~3.12 CI
├── output/                     (실행 시 생성)
├── .env.example                API 키 템플릿
├── requirements.txt
├── run_all.sh                  전체 파이프라인
├── setup_and_push.sh           GitHub 1줄 업로드 (옵션)
├── Makefile
├── LICENSE                     MIT
└── CONTRIBUTING.md
```

## 학술 참고

- Du, Tepper, Verdelhan (2018) "Deviations from Covered Interest Rate Parity"
- BIS Working Paper No 590 "Covered interest parity lost: understanding the cross-currency basis"
- BIS Bulletin No 105 (Hyun Song Shin, 2025) "US dollar's slide in April 2025: the role of FX hedging"

## 데이터 소스

| 변수 | 소스 | 무료 |
|---|---|---|
| 통안채·국고채 금리 | 한국은행 ECOS Open API | ✓ |
| SOFR·Treasury | FRED Open API | ✓ |
| USD/KRW 선물·현물 | KRX (pykrx) | ✓ |
| NDF·CRS·IRS | 서울외국환중개 SMBS | ✓ (스크래핑) |

자세한 소스 매핑은 [`docs/data_sources.md`](docs/data_sources.md) 참고.

## 라이선스

MIT. 데이터 자체의 저작권은 각 제공기관(ECOS·FRED·KRX·SMBS)에 귀속.

---

In English: USD/KRW Covered Interest Parity deviation measurement toolkit. Collects data from Bank of Korea ECOS, FRED, KRX, and Seoul Money Brokerage to compute ε = (r_KRW − r_USD) − Forward Premium. Use `bash run_all.sh START END` after setting API keys in `.env`.
