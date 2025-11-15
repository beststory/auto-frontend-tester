#!/usr/bin/env python3
"""CLI 도구 - 단독 실행용"""

import asyncio
import sys
from pathlib import Path

from runner.test_engine import TestEngine


async def run_cli_test(url: str, depth: str = "medium"):
    """CLI에서 테스트 실행"""
    print(f"\n{'='*80}")
    print(f"자동 프론트엔드 테스트 시작")
    print(f"URL: {url}")
    print(f"깊이: {depth}")
    print(f"{'='*80}\n")

    engine = TestEngine(test_depth=depth)
    result = await engine.run_test(url, save_screenshots=True, save_report=True)

    print(f"\n{'='*80}")
    print(f"테스트 완료")
    print(f"상태: {result.get('status')}")
    print(f"리포트: {result.get('report_path')}")
    print(f"스크린샷: {result.get('screenshot_path')}")
    print(f"{'='*80}\n")

    return result


def main():
    """메인 함수"""
    if len(sys.argv) < 2:
        print("사용법: python cli.py <URL> [depth]")
        print("예시: python cli.py http://192.168.1.3:9102/ medium")
        sys.exit(1)

    url = sys.argv[1]
    depth = sys.argv[2] if len(sys.argv) > 2 else "medium"

    if depth not in ["quick", "medium", "deep"]:
        print(f"잘못된 깊이: {depth} (quick/medium/deep 중 선택)")
        sys.exit(1)

    asyncio.run(run_cli_test(url, depth))


if __name__ == "__main__":
    main()
