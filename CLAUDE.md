# Auto Frontend Tester - 개발 가이드

## 프로젝트 개요

**AI 기반 자동 프론트엔드 테스트 및 리포트 생성 시스템**

URL 입력만으로 웹 페이지를 자동 테스트하고 상세한 마크다운 리포트를 생성하는 시스템입니다.

---

## 개발 환경 설정

### 필수 요구사항
- Python 3.11+
- Poetry
- Chromium (Playwright)
- Anthropic/OpenAI API 키 또는 Ollama

### 설치
```bash
cd /home/harvis/data/auto-test
./install.sh
```

### 환경 변수
```bash
cp .env.example .env
nano .env
```

**필수 설정**:
```bash
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_key
SERVER_HOST=192.168.1.3
SERVER_PORT=9104
```

---

## 주요 명령어

### 개발 서버
```bash
# API 서버 시작 (개발 모드)
./start_server.sh

# 또는 수동 실행
poetry run uvicorn api.main:app --host 192.168.1.3 --port 9104 --reload
```

### 테스트 실행
```bash
# CLI 테스트
poetry run python cli.py http://192.168.1.3:9102/ medium

# Python 스크립트
poetry run python -c "
import asyncio
from runner.test_engine import TestEngine

async def main():
    engine = TestEngine('medium')
    result = await engine.run_test('http://192.168.1.3:9102/')
    print(result)

asyncio.run(main())
"
```

### 코드 포맷팅
```bash
# Black
poetry run black . --line-length 420

# isort
poetry run isort .
```

---

## 프로젝트 구조

```
auto-test/
├── api/                    # FastAPI 백엔드
│   └── main.py            # API 엔드포인트
├── config/                # 설정
│   ├── settings.py        # 중앙 설정 관리
│   └── scheduler_config.json
├── prompts/               # AI 프롬프트
│   └── test_prompt.txt
├── runner/                # 핵심 엔진
│   ├── page_scanner.py    # Playwright 스캐너
│   ├── ai_engine.py       # AI 분석 엔진
│   ├── test_engine.py     # 테스트 오케스트레이터
│   ├── github_pusher.py   # Git 푸시
│   └── scheduler.py       # Cron 스케줄러
├── reports/               # 생성된 리포트 (gitignore)
├── screenshots/           # 스크린샷 (gitignore)
├── videos/                # 비디오 (gitignore)
└── cli.py                 # CLI 도구
```

---

## 핵심 컴포넌트

### 1. PageScanner (page_scanner.py)
Playwright 기반 페이지 스캔 및 요소 분석

**주요 메서드**:
- `navigate(url)`: 페이지 이동
- `analyze_page_structure()`: 구조 분석
- `get_interactive_elements()`: 인터랙티브 요소 추출
- `test_element_interactions()`: 자동 테스트 수행
- `take_screenshot()`: 스크린샷 저장

**사용 예시**:
```python
async with PageScanner(headless=True) as scanner:
    await scanner.navigate("http://example.com")
    structure = await scanner.analyze_page_structure()
    elements = await scanner.get_interactive_elements()
    results = await scanner.test_element_interactions()
```

### 2. AIEngine (ai_engine.py)
AI 기반 테스트 분석 및 리포트 생성

**주요 메서드**:
- `generate_test_report()`: 마크다운 리포트 생성
- `analyze_page_intent()`: 페이지 의도 분석

**지원 프로바이더**:
- Anthropic (Claude Sonnet 4.5)
- OpenAI (GPT-4)
- Ollama (로컬 LLM)

### 3. TestEngine (test_engine.py)
전체 테스트 오케스트레이션

**워크플로우**:
1. 페이지 스캔 (PageScanner)
2. 구조 분석
3. 요소 테스트
4. 로그 수집
5. AI 분석 (AIEngine)
6. 리포트 생성
7. 스크린샷 저장

### 4. FastAPI Server (api/main.py)
REST API 서버

**엔드포인트**:
- `POST /test/start`: 테스트 시작
- `GET /test/result/{id}`: 결과 조회
- `GET /test/report/{id}`: 리포트 다운로드
- `GET /test/screenshot/{id}`: 스크린샷 조회
- `POST /test/batch`: 배치 테스트

---

## 개발 워크플로우

### 새로운 테스트 시나리오 추가

1. **프롬프트 수정** (`prompts/test_prompt.txt`)
```text
## 새로운 테스트 항목
- 추가 테스트 내용
```

2. **PageScanner 확장** (`runner/page_scanner.py`)
```python
async def test_new_feature(self):
    # 새로운 테스트 로직
    pass
```

3. **TestEngine 업데이트** (`runner/test_engine.py`)
```python
# run_test 메서드에 새 테스트 추가
new_results = await scanner.test_new_feature()
```

### AI 프로바이더 추가

1. **AIEngine 수정** (`runner/ai_engine.py`)
```python
elif provider == "new_provider":
    self.client = NewProviderClient(api_key=api_key)
    self.model = "model-name"
```

2. **Settings 업데이트** (`config/settings.py`)
```python
ai_provider: Literal["anthropic", "openai", "ollama", "new_provider"]
new_provider_api_key: str = ""
```

---

## 테스트 깊이별 동작

### Quick (30초)
- 페이지 구조 분석만
- 스크린샷 저장
- 기본 네트워크/콘솔 로그

### Medium (1분)
- 페이지 구조 분석
- 상위 10개 버튼 클릭
- 상위 5개 입력창 테스트
- 스크린샷 + 상세 로그

### Deep (3분)
- 전체 요소 분석
- 모든 인터랙티브 요소 테스트
- 비디오 녹화 (옵션)
- 완전한 로그

---

## API 응답 구조

### 테스트 결과 (test_result)
```json
{
  "test_id": "test_20251115_143022",
  "url": "http://example.com",
  "status": "completed",
  "start_time": "2025-11-15T14:30:22",
  "end_time": "2025-11-15T14:31:45",
  "page_info": {
    "title": "Example Page",
    "load_time": 1.2
  },
  "structure": {
    "buttons": 15,
    "inputs": 5,
    "links": 20
  },
  "test_results": [
    {
      "type": "button",
      "element": "Submit",
      "action": "click",
      "success": true,
      "error": null
    }
  ],
  "logs": {
    "console": ["[INFO] Page loaded"],
    "network": [...]
  },
  "screenshot_path": "/path/to/screenshot.png",
  "report_path": "/path/to/report.md",
  "errors": []
}
```

---

## 에러 처리

### 페이지 로드 실패
```python
page_info = await scanner.navigate(url)
if not page_info.get("success"):
    # 재시도 또는 에러 리포트
    pass
```

### AI 호출 실패
```python
try:
    report = await ai_engine.generate_test_report(...)
except Exception as e:
    # 폴백 리포트 생성
    report = f"# 에러 발생\n\n{str(e)}"
```

### Playwright 타임아웃
```python
# settings.py에서 타임아웃 조정
default_timeout: int = 30000  # 30초
```

---

## 배포

### 로컬 개발
```bash
./start_server.sh
```

### Production (Systemd)
```bash
sudo cp auto-test.service /etc/systemd/system/
sudo systemctl enable auto-test
sudo systemctl start auto-test
```

### Docker (추후 추가 예정)
```dockerfile
FROM python:3.11-slim
# Dockerfile 작성
```

---

## 디버깅

### Headless 모드 끄기
```bash
# .env
HEADLESS=false
```

브라우저가 실제로 보이면서 테스트 실행됩니다.

### 로그 확인
```python
# API 서버 로그
poetry run uvicorn api.main:app --log-level debug

# Playwright 디버그
PLAYWRIGHT_DEBUG=1 poetry run python cli.py <url>
```

### 스크린샷 확인
```bash
ls -lh screenshots/
```

---

## 성능 최적화

### 병렬 실행
```python
# batch_test 사용
urls = ["url1", "url2", "url3"]
results = await engine.batch_test(urls)
```

### 캐싱
- 동일 URL 재테스트 시 스크린샷 재사용
- AI 응답 캐싱 (추후 구현)

### 리소스 제한
```python
# 동시 실행 제한
MAX_CONCURRENT_TESTS = 3
```

---

## 접속 정보

### API 서버
- **URL**: http://192.168.1.3:9104
- **Swagger**: http://192.168.1.3:9104/docs
- **ReDoc**: http://192.168.1.3:9104/redoc

### 생성 파일 위치
- **리포트**: `/home/harvis/data/auto-test/reports/`
- **스크린샷**: `/home/harvis/data/auto-test/screenshots/`
- **비디오**: `/home/harvis/data/auto-test/videos/`

---

## 다음 개선사항

### 단기 (1주일)
- [ ] 비디오 녹화 기능 완성
- [ ] 더 많은 테스트 시나리오
- [ ] 에러 재시도 로직

### 중기 (1개월)
- [ ] Docker 컨테이너화
- [ ] 웹 UI 대시보드
- [ ] 테스트 히스토리 DB 저장

### 장기 (3개월)
- [ ] 다중 브라우저 지원 (Firefox, Safari)
- [ ] 성능 벤치마크
- [ ] A/B 테스트 비교

---

## 문제 해결

### Playwright 설치 실패
```bash
poetry run playwright install --with-deps chromium
```

### Import 에러
```bash
export PYTHONPATH=/home/harvis/data/auto-test:$PYTHONPATH
```

### 권한 에러
```bash
chmod 755 reports screenshots videos
```

---

## 기여 가이드

1. 기능 브랜치 생성
2. 코드 작성 및 테스트
3. Black + isort 실행
4. PR 생성

---

**Last Updated**: 2025-11-15
**Version**: 1.0.0
