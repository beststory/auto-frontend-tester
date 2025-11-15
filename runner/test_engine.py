"""메인 테스트 실행 엔진"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Literal, Optional

from config.settings import settings
from runner.ai_engine import AIEngine
from runner.page_scanner import PageScanner


class TestEngine:
    """통합 테스트 실행 엔진"""

    def __init__(self, test_depth: Literal["quick", "medium", "deep"] = "medium"):
        self.test_depth = test_depth
        self.ai_engine = AIEngine(provider=settings.ai_provider, api_key=settings.anthropic_api_key if settings.ai_provider == "anthropic" else settings.openai_api_key, base_url=settings.ollama_base_url if settings.ai_provider == "ollama" else None)

    async def run_test(self, url: str, save_screenshots: bool = True, save_report: bool = True) -> Dict[str, Any]:
        """전체 테스트 실행"""

        test_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        result = {"test_id": test_id, "url": url, "start_time": datetime.now().isoformat(), "status": "running", "page_info": {}, "structure": {}, "elements": {}, "test_results": [], "logs": {}, "screenshot_path": None, "report_path": None, "errors": []}

        try:
            # 1. 페이지 스캔
            async with PageScanner(headless=settings.headless, timeout=settings.default_timeout) as scanner:

                # 페이지 이동
                print(f"[{test_id}] 페이지 이동: {url}")
                page_info = await scanner.navigate(url)

                if not page_info.get("success"):
                    result["status"] = "failed"
                    result["errors"].append(f"페이지 로드 실패: {page_info.get('error')}")
                    return result

                result["page_info"] = page_info

                # 페이지 구조 분석
                print(f"[{test_id}] 페이지 구조 분석 중...")
                structure = await scanner.analyze_page_structure()
                result["structure"] = structure

                # 인터랙티브 요소 추출
                print(f"[{test_id}] 인터랙티브 요소 추출 중...")
                elements = await scanner.get_interactive_elements()
                result["elements"] = elements

                # 스크린샷 저장
                screenshot_path = None
                screenshot_base64 = ""

                if save_screenshots:
                    screenshot_path = settings.screenshot_dir / f"{test_id}.png"
                    success = await scanner.take_screenshot(screenshot_path)
                    if success:
                        result["screenshot_path"] = str(screenshot_path)
                        print(f"[{test_id}] 스크린샷 저장: {screenshot_path}")

                # Base64 스크린샷 (AI 전송용)
                screenshot_base64 = await scanner.get_screenshot_base64()

                # 요소 인터랙션 테스트 (medium/deep)
                if self.test_depth in ["medium", "deep"]:
                    print(f"[{test_id}] 요소 인터랙션 테스트 중... (깊이: {self.test_depth})")
                    test_results = await scanner.test_element_interactions(depth=self.test_depth)
                    result["test_results"] = test_results

                    success_count = sum(1 for r in test_results if r.get("success"))
                    fail_count = len(test_results) - success_count
                    print(f"[{test_id}] 테스트 완료: {success_count} 성공, {fail_count} 실패")
                else:
                    print(f"[{test_id}] Quick 모드: 구조 분석만 수행")

                # 로그 수집
                logs = scanner.get_logs()
                result["logs"] = logs

                # 2. AI 분석 및 리포트 생성
                if save_report:
                    print(f"[{test_id}] AI 리포트 생성 중...")
                    report_content = await self.ai_engine.generate_test_report(url=url, page_info=page_info, structure=structure, elements=elements, test_results=result["test_results"], logs=logs, screenshot_base64=screenshot_base64)

                    # 리포트 저장
                    report_path = settings.report_dir / f"{test_id}.md"
                    report_path.write_text(report_content, encoding="utf-8")
                    result["report_path"] = str(report_path)
                    print(f"[{test_id}] 리포트 저장: {report_path}")

                result["status"] = "completed"
                result["end_time"] = datetime.now().isoformat()

        except Exception as e:
            result["status"] = "error"
            result["errors"].append(str(e))
            result["end_time"] = datetime.now().isoformat()
            print(f"[{test_id}] 에러 발생: {e}")

        return result

    async def batch_test(self, urls: list[str]) -> list[Dict[str, Any]]:
        """다중 URL 배치 테스트"""
        results = []

        for url in urls:
            print(f"\n{'='*80}\n배치 테스트: {url}\n{'='*80}\n")
            result = await self.run_test(url)
            results.append(result)
            await asyncio.sleep(2)  # 간격 두기

        return results
