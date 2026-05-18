# krw-cip-toolkit

[![CI](https://github.com/SINLO88/krw-cip-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/SINLO88/krw-cip-toolkit/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%20|%203.10%20|%203.11%20|%203.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

KRW/USD Covered Interest Parity (CIP) Deviation 자동 수집·계산·시각화 툴킷.

> **요약** — 한국은행 ECOS, FRED, KRX, 서울외국환중개(SMBS) 4개 공식 데이터 소스에서 1·3개월·1년 KRW IRS·USD SOFR·KRW/USD 현물·NDF 데이터를 수집해 **CIP Deviation (ε)** 를 계산합니다.
>
> ε > 0 = USD funding premium 시장 (한국 입장 차익 기회)
> ε < -20bp = 차익기회 활성
> ε < -50bp = 시장 이미 알파 반영

---

## 빠른 시작

```bash
git clone https://github.com/<your-username>/krw-cip-toolkit.git
cd krw-cip-toolkit
cp .env.example .env          # API 키 입력 (ECOS_API_KEY, FRED_API_KEY)
make install                  # pip install -r requirements.txt
make all                      # 수집 → 계산 → 차트 (output/cip_deviation.png)
```

또는 단계별:

```bash
python scripts/01_ecos_collector.py --start 2024-01-01
python scripts/02_fred_collector.py --start 2024-01-01
python scripts/03_krx_collector.py --start 2024-01-01
python scripts/04_smbs_collector.py --start 2024-01-01    # SMBS 페이지 변경 시 fallback: ECOS
python scripts/05_calc_cip.py --tenors 3M,1Y
python scripts/06_plot_timeseries.py
```

---

## 데이터 소스 (11개 시계열)

| 출처 | 항목 | API/스크래핑 | 인증 |
|---|---|---|---|
| **ECOS (한국은행)** | 기준금리, CD 91d, KRW IRS 1M/3M/1Y | REST JSON | 무료 API 키 |
| **FRED (St. Louis Fed)** | SOFR, SOFR 30D avg, 1Y Treasury | REST JSON | 무료 API 키 |
| **KRX 정보데이터시스템** | USD/KRW 분기물 선물 (만기·종가·OI) | CSV (POST) | 없음 |
| **SMBS (서울외국환중개)** | KRW/USD 현물, NDF 1M/3M/1Y, CRS basis | HTML 스크래핑 | 없음 |

자세한 매핑은 [`docs/data_sources.md`](docs/data_sources.md) 참조.

---

## CIP 공식

테너 T(년) 에서:

```
ε = (r_KRW − r_USD) × T  −  (F − S) / S
```

- `r_KRW` = KRW IRS (annualized, ACT/365)
- `r_USD` = USD SOFR OIS or Treasury (ACT/360 → ACT/365 환산)
- `S` = KRW/USD 현물 (서울외국환중개 매매기준율)
- `F` = NDF outright (SMBS) 또는 KRX 미국달러선물 분기물 보간

상세 해석: [`docs/methodology.md`](docs/methodology.md).

---

## 출력 예시

```
output/
├── ecos_rates.parquet         # 일별 KRW 금리
├── fred_rates.parquet         # 일별 USD 금리
├── krx_usdkrw_futures.parquet # 분기 선물 OHLC/만기
├── smbs_fx.parquet            # 현물 + NDF
├── cip_deviation.parquet      # ε 시계열 (1M/3M/1Y)
├── cip_deviation.csv
└── cip_deviation.png          # 시각화
```

---

## 데이터 수집 자동화 (cron)

```cron
# 매 영업일 18:00 KST 수집·계산·차트 갱신
0 18 * * 1-5  cd /path/to/krw-cip-toolkit && make all >> output/cron.log 2>&1
```

---

## Claude Code (CLI) 위임 예시

```
이 toolkit 으로 2024-01-01 ~ 오늘 CIP deviation 수집하고,
1Y deviation 이 -50bp 이하로 떨어진 구간 마킹 후 차트 만들어줘.
SMBS 스크래퍼 실패하면 페이지 구조 확인하고 04_smbs_collector.py 수정.
```

---

## 라이선스

[MIT](LICENSE) — 데이터 자체는 각 출처(BOK / Fed / KRX / SMBS) 라이선스 준수.
