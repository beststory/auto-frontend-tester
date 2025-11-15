# 🤖 Auto Frontend Tester

**AI 기반 자동 프론트엔드 테스트 및 리포트 생성 시스템**

URL 하나만 입력하면 AI가 웹 페이지를 자동으로 테스트하고, 상세한 마크다운 리포트를 생성합니다.

---

## 📋 주요 기능

### 🎯 핵심 기능
- **자동 페이지 스캔**: Playwright로 실제 브라우저에서 테스트
- **AI 시나리오 생성**: 페이지 구조 분석 후 자동 테스트 계획 수립
- **인터랙티브 테스트**: 버튼 클릭, 입력창 입력, 링크 이동 자동 수행
- **에러 감지**: 콘솔 에러, 네트워크 에러, 페이지 로드 실패 자동 탐지
- **마크다운 리포트**: AI가 분석한 상세 테스트 리포트 자동 생성
- **스크린샷 저장**: 전체 페이지 스크린샷 자동 캡처
- **GitHub 자동 푸시**: 생성된 리포트 자동 커밋/푸시
- **스케줄링**: Cron으로 매일 자동 테스트

### 🛠 기술 스택
- **Backend**: FastAPI + Python 3.11+
- **Browser Automation**: Playwright
- **AI Engine**: Claude (Anthropic) / GPT-4 (OpenAI) / Ollama
- **Storage**: 로컬 파일 시스템
- **Git**: GitPython
- **Scheduler**: Croniter

---

## 🚀 빠른 시작

### 1. 설치

```bash
cd /home/harvis/data/auto-test

# Poetry 설치 (없는 경우)
curl -sSL https://install.python-poetry.org | python3 -

# 의존성 설치
poetry install

# Playwright 브라우저 설치
poetry run playwright install chromium
```

### 2. 환경 설정

```bash
# .env 파일 생성
cp .env.example .env

# API 키 설정 (필수)
nano .env
```

**.env 필수 설정**:
```bash
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_api_key_here

SERVER_HOST=192.168.1.3
SERVER_PORT=9104
```

### 3. 서버 실행

```bash
# API 서버 시작
poetry run python -m api.main

# 또는 uvicorn 직접 실행
poetry run uvicorn api.main:app --host 192.168.1.3 --port 9104
```

서버 접속: http://192.168.1.3:9104/docs

---

## 💻 사용 방법

### 방법 1: API 사용

#### 테스트 시작
```bash
curl -X POST http://192.168.1.3:9104/test/start \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://192.168.1.3:9102/",
    "test_depth": "medium",
    "save_screenshots": true,
    "save_report": true
  }'
```

**응답**:
```json
{
  "test_id": "test_20251115_143022",
  "status": "queued",
  "message": "테스트가 큐에 추가되었습니다"
}
```

#### 결과 조회
```bash
curl http://192.168.1.3:9104/test/result/test_20251115_143022
```

#### 리포트 다운로드
```bash
curl http://192.168.1.3:9104/test/report/test_20251115_143022?format=file \
  -o report.md
```

#### 스크린샷 다운로드
```bash
curl http://192.168.1.3:9104/test/screenshot/test_20251115_143022 \
  -o screenshot.png
```

### 방법 2: CLI 사용

```bash
# 기본 실행
poetry run python cli.py http://192.168.1.3:9102/

# 깊이 지정
poetry run python cli.py http://192.168.1.3:9102/ deep

# 여러 URL 테스트
poetry run python cli.py http://example.com quick
poetry run python cli.py http://another-site.com medium
```

### 방법 3: Python 코드에서 직접 사용

```python
import asyncio
from runner.test_engine import TestEngine

async def main():
    engine = TestEngine(test_depth="medium")
    result = await engine.run_test(
        url="http://192.168.1.3:9102/",
        save_screenshots=True,
        save_report=True
    )

    print(f"리포트: {result['report_path']}")
    print(f"스크린샷: {result['screenshot_path']}")

asyncio.run(main())
```

---

## 📊 API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| `GET` | `/` | API 정보 |
| `GET` | `/health` | 헬스 체크 |
| `POST` | `/test/start` | 테스트 시작 |
| `GET` | `/test/result/{test_id}` | 결과 조회 |
| `GET` | `/test/list` | 테스트 목록 |
| `GET` | `/test/report/{test_id}` | 리포트 조회 |
| `GET` | `/test/screenshot/{test_id}` | 스크린샷 조회 |
| `DELETE` | `/test/{test_id}` | 테스트 삭제 |
| `POST` | `/test/batch` | 배치 테스트 |

자세한 API 문서: http://192.168.1.3:9104/docs

---

## ⏰ 자동 스케줄링

### 설정 파일 생성

```bash
# config/scheduler_config.json
{
  "enabled": true,
  "cron": "0 2 * * *",
  "urls": [
    "http://192.168.1.3:9102/",
    "http://example.com",
    "http://another-site.com"
  ]
}
```

### 스케줄러 실행

```bash
poetry run python -m runner.scheduler
```

### Systemd 서비스 등록

```bash
# /etc/systemd/system/auto-test-scheduler.service
[Unit]
Description=Auto Frontend Test Scheduler
After=network.target

[Service]
Type=simple
User=harvis
WorkingDirectory=/home/harvis/data/auto-test
ExecStart=/home/harvis/.local/bin/poetry run python -m runner.scheduler
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable auto-test-scheduler
sudo systemctl start auto-test-scheduler
sudo systemctl status auto-test-scheduler
```

---

## 🔗 GitHub 자동 푸시

### 설정

```bash
# .env
GITHUB_TOKEN=ghp_your_token_here
GITHUB_REPO=https://github.com/username/repo.git
GITHUB_BRANCH=main
```

### 수동 푸시

```python
from pathlib import Path
from runner.github_pusher import GitHubPusher

pusher = GitHubPusher()
report_path = Path("reports/test_20251115_143022.md")
pusher.push_report(report_path)
```

### 자동 푸시
스케줄러가 실행되면 자동으로 GitHub에 푸시됩니다.

---

## 📁 프로젝트 구조

```
auto-test/
├── api/
│   └── main.py              # FastAPI 서버
├── config/
│   ├── settings.py          # 설정 관리
│   └── scheduler_config.json # 스케줄러 설정
├── prompts/
│   └── test_prompt.txt      # AI 프롬프트 템플릿
├── runner/
│   ├── page_scanner.py      # Playwright 스캐너
│   ├── ai_engine.py         # AI 엔진
│   ├── test_engine.py       # 테스트 실행 엔진
│   ├── github_pusher.py     # GitHub 푸시
│   └── scheduler.py         # Cron 스케줄러
├── reports/                 # 생성된 리포트
├── screenshots/             # 스크린샷
├── videos/                  # 비디오 (옵션)
├── cli.py                   # CLI 도구
├── pyproject.toml           # Poetry 설정
├── .env                     # 환경 변수
└── README.md                # 문서
```

---

## 🎨 테스트 깊이

| 깊이 | 설명 | 소요 시간 |
|------|------|-----------|
| `quick` | 기본 페이지 구조만 분석 | ~30초 |
| `medium` | 구조 분석 + 주요 요소 테스트 | ~1분 |
| `deep` | 전체 요소 테스트 + 상세 분석 | ~3분 |

---

## 🔧 고급 설정

### AI 프로바이더 변경

```bash
# .env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

또는

```bash
# Ollama 로컬 실행
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
```

### Headless 모드 끄기 (디버깅용)

```bash
# .env
HEADLESS=false
```

### 비디오 녹화 활성화

```bash
# .env
SAVE_VIDEOS=true
```

---

## 📈 사용 예시

### 예시 1: Public Data Hub 테스트

```bash
poetry run python cli.py http://192.168.1.3:9102/ medium
```

**생성된 리포트**:
- `reports/test_20251115_143022.md`
- `screenshots/test_20251115_143022.png`

**리포트 내용**:
- 테스트 개요 및 통계
- 페이지별 기능 테스트 결과
- 발견된 이슈 (Critical/Medium/Low)
- UI/UX 개선 제안
- 성능 분석
- 종합 평가 및 점수

### 예시 2: 배치 테스트

```bash
curl -X POST http://192.168.1.3:9104/test/batch \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "http://192.168.1.3:9102/",
      "http://192.168.1.3:9102/dataset-detail.html?id=1"
    ],
    "test_depth": "medium"
  }'
```

---

## 🐛 트러블슈팅

### Playwright 설치 오류
```bash
poetry run playwright install --with-deps chromium
```

### 권한 오류
```bash
chmod +x cli.py
```

### API 키 오류
`.env` 파일에 올바른 API 키가 설정되어 있는지 확인하세요.

### 포트 충돌
`.env`에서 `SERVER_PORT`를 변경하세요.

---

## 📝 라이선스

MIT License

---

## 🤝 기여

이슈 및 PR 환영합니다!

---

## 📮 연락처

- **개발자**: Harvis AI
- **프로젝트**: Auto Frontend Tester
- **버전**: 1.0.0
