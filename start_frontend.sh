#!/bin/bash
# 프론트엔드 웹 서버 시작

cd /home/harvis/data/auto-test/frontend

echo "🌐 프론트엔드 서버 시작..."
echo "접속 주소: http://192.168.1.3:9105"
echo ""

python3 -m http.server 9105 --bind 192.168.1.3
