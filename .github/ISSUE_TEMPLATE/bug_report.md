---
name: Bug report
about: 버그 리포트
title: '[BUG] '
labels: bug
assignees: ''
---

## 설명
어떤 문제가 발생했는지 명확히 기술해주세요.

## 재현 단계
1. ...
2. ...
3. ...

## 기대 동작
무엇이 일어났어야 하는지.

## 실제 동작
실제로 일어난 일 + 에러 메시지/스택트레이스.

```
(에러 로그 붙여넣기)
```

## 환경
- OS: (예: Ubuntu 22.04 / macOS 14 / Windows 11)
- Python: (예: 3.11.5)
- 패키지 버전: `pip freeze | grep -iE "requests|pandas|pykrx|fredapi"`

## 데이터 소스
어느 collector에서 문제 발생?
- [ ] 01_ecos_collector.py (ECOS)
- [ ] 02_fred_collector.py (FRED)
- [ ] 03_krx_collector.py (KRX)
- [ ] 04_smbs_collector.py (SMBS)
- [ ] 05_calc_cip.py
- [ ] 06_plot_timeseries.py
- [ ] run_all.sh

## 추가 정보
스크린샷, 관련 링크 등.
