# 🚀 Auto Frontend Tester - 빠른 실행 가이드

## 1️⃣ 서버 실행 (2개의 터미널 필요)

### 터미널 1: API 서버
```bash
cd /home/harvis/data/auto-test
poetry run uvicorn api.main:app --host 192.168.1.3 --port 9104
```

### 터미널 2: 프론트엔드 서버
```bash
cd /home/harvis/data/auto-test
./start_frontend.sh
```

## 2️⃣ 웹 브라우저로 접속

**프론트엔드 주소**: http://192.168.1.3:9105

## 3️⃣ 테스트 실행

### 웹 UI에서:
1. URL 입력창에 테스트할 주소 입력 (기본값: http://192.168.1.3:9102/)
2. 테스트 깊이 선택 (Quick/Medium/Deep)
3. "테스트 시작" 버튼 클릭
4. 진행 상태를 실시간으로 확인
5. 완료 후 "결과" 버튼으로 상세 보기
6. "리포트" 버튼으로 마크다운 리포트 다운로드

## 📊 화면 구성

### 상단 섹션: 새 테스트 시작
- **URL 입력**: 테스트할 웹페이지 주소
- **테스트 깊이**: Quick (30초) / Medium (1분) / Deep (3분)
- **옵션**: 스크린샷 저장, 리포트 생성
- **진행 상태**: 실시간 진행률 표시

### 하단 섹션: 최근 테스트 목록
- 테스트 ID, URL, 상태, 시작 시간
- 액션: 결과 보기, 리포트 다운로드, 삭제

## 🎯 사용 예시

### 예시 1: Public Data Hub 테스트
```
URL: http://192.168.1.3:9102/
깊이: Medium
```

### 예시 2: 상세 페이지 테스트
```
URL: http://192.168.1.3:9102/dataset-detail.html?id=1
깊이: Quick
```

## 📁 생성되는 파일

### 리포트
위치: `/home/harvis/data/auto-test/reports/test_YYYYMMDD_HHMMSS.md`
- 테스트 개요 및 통계
- 시나리오별 실행 결과
- 발견된 이슈 (Critical/Medium/Low)
- UI/UX 개선 제안
- 성능 분석
- 종합 평가

### 스크린샷
위치: `/home/harvis/data/auto-test/screenshots/test_YYYYMMDD_HHMMSS.png`
- 전체 페이지 스크린샷 (PNG)

## 🔧 API 엔드포인트 (개발자용)

### Swagger 문서
http://192.168.1.3:9104/docs

### 주요 API
- `POST /test/start` - 테스트 시작
- `GET /test/result/{id}` - 결과 조회
- `GET /test/list` - 목록 조회
- `GET /test/report/{id}` - 리포트 다운로드
- `GET /test/screenshot/{id}` - 스크린샷 다운로드

## ⚠️ 주의사항

### API 키 설정 필요
현재는 API 키 없이 동작하지만, AI 리포트 생성을 위해서는 `.env` 파일에 API 키 설정이 필요합니다:

```bash
# .env 파일 편집
nano .env

# 다음 중 하나 설정
ANTHROPIC_API_KEY=your_key_here
# 또는
OPENAI_API_KEY=your_key_here
```

### Playwright 설치 필요
```bash
cd /home/harvis/data/auto-test
poetry run playwright install chromium
```

## 🐛 문제 해결

### 1. API 서버 연결 실패
- API 서버가 실행 중인지 확인
- 포트 9104가 사용 가능한지 확인

### 2. 프론트엔드 접속 불가
- 프론트엔드 서버가 실행 중인지 확인
- 포트 9105가 사용 가능한지 확인

### 3. 테스트 실행 실패
- Playwright가 설치되어 있는지 확인
- API 키가 올바르게 설정되어 있는지 확인

## 📚 추가 문서

- **전체 문서**: [README.md](README.md)
- **빠른 시작**: [QUICKSTART.md](QUICKSTART.md)
- **실전 예제**: [DEMO.md](DEMO.md)
- **개발 가이드**: [CLAUDE.md](CLAUDE.md)

---

**프론트엔드**: http://192.168.1.3:9105
**API 문서**: http://192.168.1.3:9104/docs
