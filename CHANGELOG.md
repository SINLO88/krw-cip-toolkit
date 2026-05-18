# Changelog

## 2026-05-18 — krw-cip-toolkit v0.2 (Anthropic Master cycle)

### Improved

- **`scripts/03_krx_collector.py`**: 기존 placeholder (실제 수집 미동작) → 실제 구현.
  - `pykrx.derivatives.get_derivative_ohlcv_by_date(prodId="USD")` 우선 호출.
  - 미설치 시 `data.krx.co.kr/comm/bldAttendant/getJsonData.cmd` 직접 POST
    (`bld=dbms/MDC/STAT/standard/MDCSTAT12501`, `prodId=KRDRVFUUSD`) 으로 fallback.
  - 영업일 루프 + 0.3s sleep, OI/만기일/종가 추출.
- **`scripts/05_calc_cip.py`**: forward 소스 fallback 체인 구현.
  - 1순위: SMBS NDF (`smbs_fx.parquet`, `table=ndf` heuristic 매칭).
  - 2순위: KRX 분기 forward 보간.
  - SOFR ACT/360 → ACT/365 자동 환산.
  - bp 단위 출력 (`cip_dev_<tenor>_bp`).
- **`README.md`**: CI 배지 URL을 `SINLO88/krw-cip-toolkit` 로 정정 (mirror 원본 경로 stale 였음).
  Python 버전 배지 정밀화 (3.9 ~ 3.12), 빠른 시작 / 출력 예시 / cron 예시 추가.

### Background

이 변경은 5/18 14:00 KST CIP Deviation 신규 대형 프로젝트 (Task #54) 발주의 일환.
사용자 가설: 1Y CIP < −20bp = thesis alpha valid, < −50bp = 이미 가격 반영.

기존 placeholder collector 들은 toolkit 의 "동작 보장" 을 깨뜨림 (KRX 미수집 → CIP 미계산).
본 패치로 ECOS + FRED + KRX (실수집) + SMBS (best-effort) 4 소스가 모두 실제 데이터를 산출.
