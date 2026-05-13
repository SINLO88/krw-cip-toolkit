# Methodology

USD/KRW CIP deviation 측정 방법론.

## 1. Covered Interest Parity (CIP)

CIP는 무위험 차익거래가 작동한다면 두 통화의 현물·선물·금리가 다음 관계를 만족한다는 이론.

```
(1 + r_d × t/360)        F
─────────────────── = ─────
(1 + r_f × t/360)        S
```

- `S`: 현물환율 (KRW per USD)
- `F`: 만기 t일 후 선물환율
- `r_d`: 자국통화(KRW) 금리
- `r_f`: 외국통화(USD) 금리

이를 풀면 다음과 같은 관계식이 나옵니다.

```
F/S − 1 ≈ (r_d − r_f) × t/360         (포워드 프리미엄 ≈ 금리차)
```

## 2. CIP Deviation (ε)

실제 시장에서는 CIP가 정확히 성립하지 않습니다. 이 괴리를 측정한 값이 ε.

```
ε = (r_d − r_f) − (F − S)/S × 360/t
```

직관적으로:
- `ε > 0`: 시장이 KRW 약세를 베팅 (선물환율이 금리차 대비 비싸지 않음 = 헤지 비용 작음)
- `ε < 0`: 시장이 KRW 강세를 베팅 (선물 디스카운트 큼 = 헤지 비용 큼)
- `ε ≈ 0`: 방향성 미반영 (단순 금리차만 가격에 반영)

## 3. 본 toolkit 적용

| 항목 | 변수 | 측정 만기 | 데이터 |
|---|---|---|---|
| 단기 ε | ε_3M | 3개월 | 통안채 91일물 − Term SOFR 3M − KRX 분기선물 |
| 중기 ε | ε_1Y | 1년 | 국고채 1Y − US Treasury 1Y − KRX 연간 또는 NDF 12M |
| 장기 ε | ε_3Y | 3년 | 국고채 3Y − Treasury 3Y − CRS 3Y |

## 4. 해석 기준

| ε (bp) | 함의 |
|---|---|
| ε > +10 | 시장이 KRW 약세 베팅. 본 thesis 강한 알파 (시장이 강세 방향 미반영) |
| -20 < ε < +10 | 거의 중립. Thesis 알파 기회 양호 |
| -50 < ε < -20 | 시장이 강세 일부 반영. 알파 점진 약화 |
| ε < -50 | 강세 다 반영. 추가 않파 제한적 |

## 5. 알려진 caveats

### A. CIP가 깨지는 이유 (Du, Tepper, Verdelhan 2018)
- 글로벌 은행 규제 변화 (Basel III, LCR)
- 분기말·연말 윈도드레싱
- 통화별 헤지 수요 비대칭
- SWAP 시장 유동성

### B. 한국 특수 요인
- 외환 영업거래 시간 제약 (2026.7월 24시간 거래로 일부 완화)
- 외국인 KRW 채권 직접투자 제약 일부 잔존
- 정부 외환정책 개입 (스무딩 오퍼레이션)

### C. 데이터 한계
- KRX 미국달러선물은 USD 10,000 단위. 분기물(3·6·9·12월)은 거래 활발, 나머지 월물은 유동성 낮음
- SMBS NDF는 OTC. 호가 기준이므로 실제 거래 가격과 다를 수 있음
- Term SOFR vs 91일 통안채: 만기 정확히 일치하지 않음 (일자 보정 필요)

### D. 환율 표기
한국 시장 관행상 KRW/USD를 "USD/KRW = 1,470원"으로 표기.
- 위 공식에서 `S`는 KRW per USD (수치적으로 1,470)
- "원화 강세" = `S` 감소 = USD/KRW 환율 하락

## 6. 보조 지표

CIP 외에 thesis 모니터링에 함께 보면 유용한 지표:
- KRW NEER / REER (BIS)
- 외화예금 잔액 (한국은행)
- 외국인 채권 보유 잔액 (금감원)
- KRX 미국달러선물 미결제약정 (KRX)
- 한·미 정책금리차

## 7. 참고문헌

- Du, W., Tepper, A., Verdelhan, A. (2018). Deviations from Covered Interest Rate Parity. *Journal of Finance*, 73(3).
- Borio, McCauley, McGuire, Sushko (2016). Covered interest parity lost: understanding the cross-currency basis. *BIS Quarterly Review*, September.
- Shin, H. S. (2025). US dollar's slide in April 2025: the role of FX hedging. *BIS Bulletin No. 105*.
- Frankel, J. (2015). The Plaza Accord, 30 Years Later. *NBER WP #21813*.
- Aizenman, Jinjarak, Park (2024). Understanding Korea's Long-Run Real Exchange Rate Behavior. *NBER WP #32769*.
