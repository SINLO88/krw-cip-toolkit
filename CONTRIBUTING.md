# Contributing

기여 환영합니다. 작은 PR이라도 좋습니다.

## 개발 환경

```bash
git clone https://github.com/SINLO88/-turerichbot.git
cd -turerichbot
git checkout krw-cip-toolkit
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# .env 편집
```

## PR 가이드라인

1. 새 브랜치 (`feature/...` 또는 `fix/...`)에서 작업
2. 한 PR은 한 가지 변경만
3. 커밋 메시지는 [Conventional Commits](https://www.conventionalcommits.org/) 권장
   - `feat: ...` 새 기능
   - `fix: ...` 버그 수정
   - `docs: ...` 문서 변경
   - `refactor: ...` 리팩토링
4. PR 본문에는 변경 이유·테스트 방법·참고 자료 명시

## 코드 스타일

- Python: PEP 8 준수 (`black` 권장)
- 타입 힌트 권장
- 함수마다 짧은 docstring

## 데이터 소스 추가 시

새 데이터 소스를 추가하려면:
1. `docs/data_sources.md`에 소스 설명 추가
2. `scripts/`에 collector 스크립트 추가 (번호 순)
3. `05_calc_cip.py`에서 통합
4. `run_all.sh`에 호출 추가

## 이슈 리포트

버그 발견 시 [bug_report 템플릿](.github/ISSUE_TEMPLATE/bug_report.md) 사용.
