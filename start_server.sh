#!/bin/bash
# API 서버 시작 스크립트

cd /home/harvis/data/auto-test

echo "🚀 Auto Frontend Tester API 서버 시작..."

# Poetry 환경에서 실행
poetry run uvicorn api.main:app \
  --host 192.168.1.3 \
  --port 9104 \
  --reload
