# 🎬 데모 - 실전 예제

## Public Data Hub 테스트 실행

이 가이드는 실제로 http://192.168.1.3:9102/ 를 테스트하는 과정을 보여줍니다.

---

## 준비 단계

### 1. 설치 확인
```bash
cd /home/harvis/data/auto-test
ls -la
```

### 2. API 키 설정
```bash
# .env 파일이 없다면
cp .env.example .env

# API 키 입력
nano .env
```

**.env 최소 설정**:
```bash
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-api03-...your-key-here
SERVER_HOST=192.168.1.3
SERVER_PORT=9104
```

---

## 방법 1: CLI로 즉시 테스트

### 실행
```bash
poetry run python cli.py http://192.168.1.3:9102/ medium
```

### 예상 출력
```
================================================================================
자동 프론트엔드 테스트 시작
URL: http://192.168.1.3:9102/
깊이: medium
================================================================================

[test_20251115_143022] 페이지 이동: http://192.168.1.3:9102/
[test_20251115_143022] 페이지 구조 분석 중...
[test_20251115_143022] 인터랙티브 요소 추출 중...
[test_20251115_143022] 스크린샷 저장: /home/harvis/data/auto-test/screenshots/test_20251115_143022.png
[test_20251115_143022] 요소 인터랙션 테스트 중...
[test_20251115_143022] 테스트 완료: 12 성공, 3 실패
[test_20251115_143022] AI 리포트 생성 중...
[test_20251115_143022] 리포트 저장: /home/harvis/data/auto-test/reports/test_20251115_143022.md

================================================================================
테스트 완료
상태: completed
리포트: /home/harvis/data/auto-test/reports/test_20251115_143022.md
스크린샷: /home/harvis/data/auto-test/screenshots/test_20251115_143022.png
================================================================================
```

### 결과 확인
```bash
# 리포트 열기
cat reports/test_20251115_143022.md

# 또는 VSCode에서
code reports/test_20251115_143022.md

# 스크린샷 보기
xdg-open screenshots/test_20251115_143022.png
```

---

## 방법 2: API 서버 사용

### 1. 서버 시작
```bash
./start_server.sh
```

**터미널 출력**:
```
🚀 Auto Frontend Tester API 서버 시작...
INFO:     Uvicorn running on http://192.168.1.3:9104
INFO:     Application startup complete.
```

### 2. 브라우저에서 API 문서 열기
http://192.168.1.3:9104/docs

### 3. API로 테스트 시작

#### curl 사용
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
  "message": "테스트가 큐에 추가되었습니다. ID: test_20251115_143022"
}
```

#### 또는 httpie 사용
```bash
http POST http://192.168.1.3:9104/test/start \
  url=http://192.168.1.3:9102/ \
  test_depth=medium \
  save_screenshots:=true \
  save_report:=true
```

### 4. 결과 확인
```bash
# 상태 조회
curl http://192.168.1.3:9104/test/result/test_20251115_143022 | jq

# 리포트 다운로드
curl http://192.168.1.3:9104/test/report/test_20251115_143022?format=file \
  -o my_report.md

# 스크린샷 다운로드
curl http://192.168.1.3:9104/test/screenshot/test_20251115_143022 \
  -o my_screenshot.png
```

### 5. 전체 테스트 목록
```bash
curl http://192.168.1.3:9104/test/list | jq
```

---

## 방법 3: Python 스크립트

### test_demo.py 생성
```python
#!/usr/bin/env python3
"""Public Data Hub 자동 테스트 데모"""

import asyncio
from pathlib import Path
from runner.test_engine import TestEngine


async def main():
    print("\n" + "="*80)
    print("Public Data Hub 자동 테스트 시작")
    print("="*80 + "\n")

    # 테스트 엔진 초기화
    engine = TestEngine(test_depth="medium")

    # 테스트 실행
    result = await engine.run_test(
        url="http://192.168.1.3:9102/",
        save_screenshots=True,
        save_report=True
    )

    # 결과 출력
    print("\n" + "="*80)
    print("테스트 완료!")
    print("="*80)
    print(f"상태: {result['status']}")
    print(f"페이지 제목: {result['page_info'].get('title')}")
    print(f"로드 시간: {result['page_info'].get('load_time'):.2f}초")
    print(f"\n감지된 요소:")
    print(f"  - 버튼: {result['structure'].get('buttons')}개")
    print(f"  - 입력창: {result['structure'].get('inputs')}개")
    print(f"  - 링크: {result['structure'].get('links')}개")
    print(f"\n테스트 결과:")
    success = sum(1 for r in result['test_results'] if r.get('success'))
    total = len(result['test_results'])
    print(f"  - 성공: {success}/{total}")
    print(f"\n생성된 파일:")
    print(f"  - 리포트: {result['report_path']}")
    print(f"  - 스크린샷: {result['screenshot_path']}")
    print("="*80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
```

### 실행
```bash
poetry run python test_demo.py
```

---

## 방법 4: 배치 테스트 (여러 페이지)

### API 사용
```bash
curl -X POST http://192.168.1.3:9104/test/batch \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "http://192.168.1.3:9102/",
      "http://192.168.1.3:9102/dataset-detail.html?id=1",
      "http://192.168.1.3:9102/dataset-detail.html?id=2"
    ],
    "test_depth": "quick"
  }'
```

**응답**:
```json
{
  "batch_id": "batch_20251115_143500",
  "test_ids": [
    "batch_20251115_143500_1",
    "batch_20251115_143500_2",
    "batch_20251115_143500_3"
  ],
  "total": 3,
  "message": "3개의 테스트가 큐에 추가되었습니다"
}
```

### 배치 결과 확인
```bash
# 각 테스트 결과 조회
for id in batch_20251115_143500_{1..3}; do
  echo "=== $id ==="
  curl -s http://192.168.1.3:9104/test/result/$id | jq '.status, .page_info.title'
  echo
done
```

---

## 생성된 리포트 예시

### 파일 위치
```bash
ls -lh reports/
# -rw-r--r-- 1 harvis harvis 24K 11월 15 14:30 test_20251115_143022.md
```

### 리포트 내용 미리보기
```bash
head -50 reports/test_20251115_143022.md
```

**예시 리포트 구조**:
```markdown
# Public Data Hub 웹사이트 테스트 리포트

## 테스트 개요
- **URL**: http://192.168.1.3:9102/
- **테스트 일시**: 2025-11-15 14:30:22
- **총 테스트 케이스**: 15개
- **성공**: 12개 (80%)
- **실패**: 2개 (13%)
- **경고**: 1개 (7%)

## 페이지 정보
- **제목**: Public Data Hub - 공공 데이터 플랫폼
- **로드 시간**: 1.2초
- **감지된 요소**: 버튼 15개, 입력창 5개, 링크 20개

## 테스트 시나리오 및 결과

### ✅ 시나리오 1: 검색창 입력
- **예상**: 입력값 정상 반영
- **결과**: ✅ 성공

### ❌ 시나리오 2: API 데이터 로드
- **예상**: 데이터셋 목록 표시
- **결과**: ❌ 실패 - 500 에러

[... 나머지 리포트 ...]
```

---

## 스크린샷 확인

### 파일 위치
```bash
ls -lh screenshots/
# -rw-r--r-- 1 harvis harvis 156K 11월 15 14:30 test_20251115_143022.png
```

### 이미지 보기
```bash
# 리눅스
xdg-open screenshots/test_20251115_143022.png

# 또는 파이어폭스
firefox screenshots/test_20251115_143022.png
```

---

## 자동 스케줄링 테스트

### 1. 스케줄러 설정
```bash
# 설정 파일 생성
cat > config/scheduler_config.json <<EOF
{
  "enabled": false,
  "cron": "*/5 * * * *",
  "urls": [
    "http://192.168.1.3:9102/"
  ]
}
EOF
```

### 2. 한 번만 실행 (테스트)
```bash
poetry run python -c "
import asyncio
from runner.scheduler import TestScheduler
from pathlib import Path

async def main():
    scheduler = TestScheduler(Path('config/scheduler_config.json'))
    await scheduler.run_scheduled_tests()

asyncio.run(main())
"
```

### 3. 백그라운드 실행
```bash
nohup poetry run python -m runner.scheduler > scheduler.log 2>&1 &
```

### 4. 로그 확인
```bash
tail -f scheduler.log
```

---

## 문제 해결

### Playwright 미설치
```bash
poetry run playwright install chromium
poetry run playwright install-deps chromium
```

### 포트 충돌
```bash
# 다른 포트 사용
sed -i 's/SERVER_PORT=9104/SERVER_PORT=9105/' .env
./start_server.sh
```

### API 키 오류
```bash
# .env 파일 확인
cat .env | grep API_KEY

# 키가 비어있으면 다시 입력
nano .env
```

### 권한 에러
```bash
chmod 755 reports screenshots videos
chmod +x cli.py install.sh start_server.sh
```

---

## 다음 단계

### 더 깊은 테스트
```bash
poetry run python cli.py http://192.168.1.3:9102/ deep
```

### 다른 페이지 테스트
```bash
poetry run python cli.py http://192.168.1.3:9102/dataset-detail.html?id=1
```

### GitHub 푸시 설정
```bash
# .env에 추가
echo "GITHUB_TOKEN=ghp_your_token" >> .env
echo "GITHUB_REPO=https://github.com/username/repo.git" >> .env
```

---

**축하합니다!** 🎉

첫 자동 테스트를 완료했습니다. 이제 다음을 시도해보세요:
- 다른 웹사이트 테스트
- API 통합
- 자동 스케줄링
- GitHub 푸시

더 자세한 내용은 [README.md](README.md)와 [QUICKSTART.md](QUICKSTART.md)를 참고하세요.
