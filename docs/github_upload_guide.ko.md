# GitHub 업로드 가이드

이 toolkit을 본인 계정 또는 조직에 별도 repo로 올리고 싶을 때 참고.
현재는 `SINLO88/-turerichbot` repo의 `krw-cip-toolkit` 브랜치에 호스팅되어 있습니다.

## 옵션 1. setup_and_push.sh (한 줄)

```bash
cd krw-cip-toolkit
bash setup_and_push.sh
```

자동 수행:
1. `gh` CLI 설치 여부 확인
2. GitHub 로그인 (필요 시 브라우저 자동 오픈)
3. 신규 public repo 생성 (이름 = 현재 폴더명)
4. 전체 파일 push
5. Topics 자동 등록

옵션:
```bash
bash setup_and_push.sh --private              # private repo
bash setup_and_push.sh --name my-fx-tool      # 이름 변경
```

## 옵션 2. gh CLI 수동

```bash
# 0. gh 설치 (한 번)
brew install gh        # macOS
sudo apt install gh    # Ubuntu/Debian
winget install GitHub.cli  # Windows

# 1. 로그인 (한 번)
gh auth login

# 2. 폴더 → repo
cd krw-cip-toolkit
git init -b main
git add .
git commit -m "Initial commit"
gh repo create krw-cip-toolkit --public --source=. --push
```

## 옵션 3. 웹 드래그앤드롭

`gh`도 git도 없는 환경에서:

1. https://github.com/new 접속
2. Repository name: `krw-cip-toolkit`
3. **README/gitignore/license 체크박스는 해제** (충돌 방지)
4. Create repository
5. 생성된 페이지의 "uploading an existing file" 클릭
6. 폴더의 모든 파일을 끌어다 놓기
7. Commit changes

## 옵션 4. Git 표준 push

```bash
cd krw-cip-toolkit
git init -b main
git add .
git commit -m "Initial commit"
# 빈 repo는 사전에 https://github.com/new 에서 만들고 와야 함
git remote add origin https://github.com/<USERNAME>/krw-cip-toolkit.git
git push -u origin main
```

## 옵션 5. Claude Code (CLI) 위임

Anthropic의 로컬 CLI:

```bash
# 1회 설치
curl -fsSL https://claude.ai/install.sh | bash
claude  # 로그인

# 이후
cd krw-cip-toolkit
claude "이 폴더를 내 GitHub에 krw-cip-toolkit이라는 이름으로 새 public repo 만들고 push해줘"
```

Claude Code가 `gh repo create` 실행 → GitHub에 직접 push.

## 권장 Topics

repo Settings → About에 다음 토픽 추가:
- `korean-won`
- `covered-interest-parity`
- `ecos-api`
- `fred-api`
- `krx`
- `time-series`
- `fx`
- `interest-rate-parity`

## CI 활성화

`.github/workflows/ci.yml`이 포함되어 있으므로 push 후 자동으로 GitHub Actions가 실행됨.
- Python 3.9, 3.10, 3.11, 3.12 매트릭스에서 문법 검사 + smoke test 자동 실행
- 결과는 repo 페이지의 Actions 탭에서 확인

## CI Secrets (선택)

CI에서 실제 데이터 수집 테스트도 돌리려면:
- repo Settings → Secrets and variables → Actions
- `ECOS_API_KEY`, `FRED_API_KEY` 추가
- `ci.yml`에서 `env:` 블록으로 주입

## 라이선스 표기

본 toolkit은 MIT. fork 후 자신의 추가 코드는 자유롭게 다른 라이선스로 변경 가능 (단, 원본 MIT 표기는 유지).
