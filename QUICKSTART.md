# ⚡ 빠른 시작 가이드

## 5분 안에 첫 테스트 실행하기

### 1️⃣ 설치 (1분)

```bash
cd /home/harvis/data/auto-test
./install.sh
```

### 2️⃣ API 키 설정 (1분)

```bash
nano .env
```

**최소 설정**:
```bash
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_api_key_here
```

💡 **팁**:
- Anthropic 키가 없으면 `AI_PROVIDER=openai`로 변경
- 로컬 Ollama 사용 시 `AI_PROVIDER=ollama`

### 3️⃣ 첫 테스트 실행 (3분)

```bash
# CLI로 즉시 실행
poetry run python cli.py http://192.168.1.3:9102/ medium
```

**결과**:
- 📄 리포트: `reports/test_YYYYMMDD_HHMMSS.md`
- 📸 스크린샷: `screenshots/test_YYYYMMDD_HHMMSS.png`

---

## 🚀 API 서버 사용

### 서버 시작

```bash
./start_server.sh
```

접속: http://192.168.1.3:9104/docs

### 테스트 요청

```bash
curl -X POST http://192.168.1.3:9104/test/start \
  -H "Content-Type: application/json" \
  -d '{"url": "http://192.168.1.3:9102/", "test_depth": "medium"}'
```

### 결과 확인

```bash
# 결과 조회
curl http://192.168.1.3:9104/test/result/test_20251115_143022

# 리포트 다운로드
curl http://192.168.1.3:9104/test/report/test_20251115_143022?format=file -o report.md

# 스크린샷 다운로드
curl http://192.168.1.3:9104/test/screenshot/test_20251115_143022 -o screenshot.png
```

---

## 📊 생성되는 리포트 예시

```markdown
# 웹사이트 자동 테스트 리포트

## 테스트 개요
- **URL**: http://192.168.1.3:9102/
- **테스트 일시**: 2025-11-15 14:30:22
- **총 테스트 케이스**: 15개
- **성공**: 12개 (80%)
- **실패**: 2개 (13%)
- **경고**: 1개 (7%)

## 테스트 시나리오 및 결과

### ✅ 시나리오 1: 검색창 입력 테스트
- **테스트 단계**: 검색창에 "테스트" 입력
- **예상 결과**: 입력값 정상 반영
- **실제 결과**: 정상 동작
- **상태**: ✅ 성공

### ❌ 시나리오 2: 필터 버튼 클릭
- **테스트 단계**: 카테고리 필터 버튼 클릭
- **예상 결과**: 필터 적용
- **실제 결과**: 콘솔 에러 발생
- **상태**: ❌ 실패

## 발견된 이슈

### 🔴 Critical (치명적)
1. **API 응답 오류**
   - 위치: `/api/v1/jobs` 엔드포인트
   - 에러: 500 Internal Server Error
   - 영향도: 높음 - 수집 작업 데이터 표시 불가
   - 우선순위: P1

### 🟡 Medium (중간)
1. **alert() 사용**
   - 위치: API 복사 기능
   - 문제: 구식 UI 패턴
   - 제안: 토스트 알림으로 교체
   - 우선순위: P2

## UI/UX 개선 제안
1. 검색 디바운싱 적용 (300ms)
2. 로딩 스피너 추가
3. 접근성 개선 (키보드 네비게이션)

## 성능 분석
- 페이지 로드 시간: 1.2초 (양호)
- API 평균 응답 시간: 120ms (우수)

## 종합 평가
- **전체 점수**: 7.8/10 (양호)
- **강점**: 다크 테마, 직관적 UI, 빠른 응답
- **약점**: 에러 처리, 접근성

## 다음 단계 제안
1. [P1] API 500 에러 수정
2. [P2] alert() → 토스트 알림 교체
3. [P3] 검색 디바운싱 적용
```

---

## ⏰ 자동 스케줄링 설정 (옵션)

### 1. 설정 파일 편집

```bash
nano config/scheduler_config.json
```

```json
{
  "enabled": true,
  "cron": "0 2 * * *",
  "urls": [
    "http://192.168.1.3:9102/",
    "http://example.com"
  ]
}
```

### 2. 스케줄러 실행

```bash
poetry run python -m runner.scheduler
```

---

## 🎯 다음 단계

### 더 알아보기
- 📚 [전체 문서](README.md)
- 🔧 [API 문서](http://192.168.1.3:9104/docs)
- 🐛 [트러블슈팅](README.md#트러블슈팅)

### 고급 기능
- GitHub 자동 푸시 설정
- Systemd 서비스 등록
- 배치 테스트
- 커스텀 AI 프롬프트

---

## ❓ 자주 묻는 질문

**Q: API 키가 없어요**
- Anthropic: https://console.anthropic.com/
- OpenAI: https://platform.openai.com/
- Ollama: 로컬 설치 (API 키 불필요)

**Q: Playwright 에러가 나요**
```bash
poetry run playwright install --with-deps chromium
```

**Q: 포트가 이미 사용 중이에요**
`.env`에서 `SERVER_PORT`를 다른 번호로 변경하세요.

**Q: 테스트가 너무 오래 걸려요**
`test_depth`를 `quick`으로 설정하세요.

---

## 💡 유용한 팁

### 여러 URL 한 번에 테스트
```bash
for url in "http://site1.com" "http://site2.com" "http://site3.com"; do
  poetry run python cli.py "$url" medium
  sleep 5
done
```

### 결과를 Slack으로 전송
```bash
result=$(poetry run python cli.py http://example.com medium)
report_path=$(echo "$result" | grep "리포트:" | awk '{print $2}')
curl -X POST -H 'Content-type: application/json' \
  --data "{\"text\":\"테스트 완료: $report_path\"}" \
  YOUR_SLACK_WEBHOOK_URL
```

### 특정 시간에 테스트 (Cron)
```bash
# crontab -e
0 2 * * * cd /home/harvis/data/auto-test && poetry run python cli.py http://example.com
```

---

축하합니다! 🎉 첫 테스트를 완료했습니다.
