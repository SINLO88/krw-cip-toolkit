# Data Sources

CIP deviation 계산에 필요한 11개 변수의 데이터 소스 매핑.

## 변수 매트릭스

| # | 변수 | 의미 | 소스 | 코드/심볼 | API 키 |
|---|---|---|---|---|---|
| 1 | `r_KRW_91D` | 통안채 91일물 | ECOS | `722Y001` (월) / `817Y002` (일별) | ECOS |
| 2 | `r_KRW_1Y` | 국고채 1년물 | ECOS | `817Y002` 코드 내 | ECOS |
| 3 | `r_KRW_3Y` | 국고채 3년물 | ECOS | `817Y002` | ECOS |
| 4 | `r_KRW_5Y` | 국고채 5년물 | ECOS | `817Y002` | ECOS |
| 5 | `r_USD_3M` | Term SOFR 3M | FRED | `SOFR90DAYAVG` | FRED |
| 6 | `r_USD_1Y` | Treasury 1Y | FRED | `DGS1` | FRED |
| 7 | `r_USD_3Y` | Treasury 3Y | FRED | `DGS3` | FRED |
| 8 | `r_USD_5Y` | Treasury 5Y | FRED | `DGS5` | FRED |
| 9 | `S` | USD/KRW 현물 | KRX (pykrx) | spot | 없음 |
| 10 | `F_3M` | KRX 미국달러선물 분기물 | KRX (pykrx) | USDQ` | 없음 |
| 11 | `F_1Y_NDF` | NDF 12M | SMBS | 스크래핑 | 없음 |

## A. 한국은행 ECOS

### 가입
1. https://ecos.bok.or.kr/api/#/AuthKey 접속
2. 이메일 인증 → 키 발급 (즉시, 무료)
3. `.env`에 `ECOS_API_KEY=...` 입력

### 주요 통계 코드
| 통계표 | 코드 | 주기 | 용도 |
|---|---|---|---|
| 시장금리 (일별) | `817Y002` | D | 통안채 91D, 국고 1Y/3Y/5Y |
| 통화별 환율 | `731Y001` | D | KRW/USD 매매기준율 (백업용) |
| 정책금리 | `722Y001` | D | 기준금리 |

### API 호출 형식
```
http://ecos.bok.or.kr/api/StatisticSearch/{API_KEY}/json/kr/1/1000/817Y002/D/{START}/{END}/{ITEM_CODE}
```
- `{START}`, `{END}`: `YYYYMMDD`
- `{ITEM_CODE}`: 시계열 항목 코드

### 기타
- 한 번에 최대 10,000건 조회 가능 (또는 페이지네이션)
- 일별 통계는 영업일 기준

## B. FRED (St. Louis Fed)

### 가입
1. https://fred.stlouisfed.org/docs/api/api_key.html → "Request an API Key"
2. 무료 등록 (즉시)
3. `.env`에 `FRED_API_KEY=...` 입력

### 주요 시리즈
| 시리즈 ID | 설명 | 주기 |
|---|---|---|
| `SOFR` | Secured Overnight Financing Rate | D |
| `SOFR30DAYAVG` | 30-day Average SOFR | D |
| `SOFR90DAYAVG` | 90-day Average SOFR | D |
| `SOFR180DAYAVG` | 180-day Average SOFR | D |
| `DGS1` | 1-Year Treasury Constant Maturity | D |
| `DGS3` | 3-Year Treasury Constant Maturity | D |
| `DGS5` | 5-Year Treasury Constant Maturity | D |
| `DGS10` | 10-Year Treasury Constant Maturity | D |
| `FEDFUNDS` | Federal Funds Rate | M |
| `DEXKOUS` | KRW/USD Exchange Rate (백업) | D |

### API 호출 (fredapi 라이브러리)
```python
from fredapi import Fred
fred = Fred(api_key=os.environ["FRED_API_KEY"])
s = fred.get_series("SOFR90DAYAVG", observation_start="2024-01-01")
```

## C. KRX (pykrx)

API 키 불필요. 라이브러리만 설치.

### 주요 함수
```python
from pykrx import stock, bond

# USD/KRW 현물 (KRX 공시)
# pykrx에는 직접 spot 없음 → ECOS 또는 FRED 백업 사용

# KRX 미국달러선물
# pykrx.derivative 또는 KRX 홈페이지 직접 크롤링
```

### KRX 미국달러선물 명세
- 계약 단위: USD 10,000
- 결제월: 매월 (단 1년 이후는 분기월만 활발)
- 최종거래일: 결제월 셋째 월요일 (공휴일 시 직전 영업일)
- 호가 단위: 0.10원
- 위탁증거금률: 약 5.28% (월별 갱신)

### KRX OpenAPI 대안
한국거래소 정보데이터시스템 OpenAPI (http://data.krx.co.kr) 이용 가능. 별도 키 필요.

## D. 서울외국환중개 (SMBS)

### URL
- https://www.smbs.biz/ExRate/StdExRate.jsp (NDF / 매매기준율)
- https://www.smbs.biz/IRS/ (IRS 호가)
- https://www.smbs.biz/CRS/ (CRS 호가)

### 형식
HTML 페이지 → BeautifulSoup으로 파싱.

### 주요 호가
| 상품 | 만기 | 사용처 |
|---|---|---|
| NDF | 1M, 3M, 6M, 9M, 12M | F_3M, F_1Y 백업 |
| CRS | 1Y, 2Y, 3Y, 5Y, 10Y | 장기 ε |
| IRS | 1Y, 2Y, 3Y, 5Y, 10Y | r_KRW 보강 |

### 주의
- 사이트 구조 변경 시 selector 갱신 필요
- 정기 정비시간 (보통 새벽) 응답 없음
- 호가는 영업일 데일리. 시간별 데이터 아님

## E. 백업 소스

primary source 장애 시:
- ECOS 장애 → KRX OpenAPI, 한국은행 정기간행물
- FRED 장애 → Treasury Direct, Bloomberg Terminal
- KRX 장애 → 서울외국환중개, Yahoo Finance (KRW=X)
- SMBS 장애 → 인포맥스 (유료), 연합인포맥스

## F. 데이터 일자 보정

서로 다른 시장(한국·미국)의 영업일이 다르므로 outer join 후 forward fill 또는 다음 영업일 보간.

```python
df = df_kr.join(df_us, how="outer").ffill()
```
