#!/bin/bash
# 설치 스크립트

set -e

echo "📦 Auto Frontend Tester 설치 시작..."

cd /home/harvis/data/auto-test

# Poetry 설치 확인
if ! command -v poetry &> /dev/null; then
    echo "Poetry가 설치되어 있지 않습니다. 설치 중..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
fi

# 의존성 설치
echo "📦 Python 패키지 설치 중..."
poetry install

# Playwright 브라우저 설치
echo "🌐 Playwright 브라우저 설치 중..."
poetry run playwright install chromium
poetry run playwright install-deps chromium

# .env 파일 생성
if [ ! -f .env ]; then
    echo "⚙️ .env 파일 생성 중..."
    cp .env.example .env
    echo "✅ .env 파일이 생성되었습니다. API 키를 설정하세요."
fi

# 스크립트 실행 권한 부여
chmod +x cli.py
chmod +x start_server.sh
chmod +x install.sh

# 디렉토리 권한 확인
mkdir -p reports screenshots videos
chmod 755 reports screenshots videos

echo ""
echo "✅ 설치 완료!"
echo ""
echo "다음 단계:"
echo "1. .env 파일에서 API 키 설정"
echo "   nano .env"
echo ""
echo "2. API 서버 시작"
echo "   ./start_server.sh"
echo ""
echo "3. 또는 CLI로 테스트"
echo "   poetry run python cli.py http://example.com"
echo ""
