"""Playwright 기반 페이지 스캐너"""

import asyncio
import base64
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from playwright.async_api import Browser, Page, Playwright, async_playwright


class PageScanner:
    """웹 페이지 스캔 및 요소 분석 클래스"""

    def __init__(self, headless: bool = True, timeout: int = 30000):
        self.headless = headless
        self.timeout = timeout
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.console_logs: List[str] = []
        self.network_logs: List[Dict[str, Any]] = []

    async def __aenter__(self):
        """Context manager 진입"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless, args=["--disable-blink-features=AutomationControlled"])
        self.page = await self.browser.new_page()

        # 로그 수집 설정
        self.page.on("console", lambda msg: self.console_logs.append(f"[{msg.type.upper()}] {msg.text}"))
        self.page.on("response", self._handle_response)

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager 종료"""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def _handle_response(self, response):
        """네트워크 응답 핸들러"""
        self.network_logs.append({"url": response.url, "status": response.status, "method": response.request.method, "time": datetime.now().isoformat()})

    async def navigate(self, url: str) -> Dict[str, Any]:
        """페이지 이동 및 기본 정보 수집"""
        try:
            start_time = datetime.now()
            await self.page.goto(url, wait_until="networkidle", timeout=self.timeout)
            load_time = (datetime.now() - start_time).total_seconds()

            title = await self.page.title()

            return {"success": True, "url": url, "title": title, "load_time": load_time, "timestamp": datetime.now().isoformat()}

        except Exception as e:
            return {"success": False, "url": url, "error": str(e), "timestamp": datetime.now().isoformat()}

    async def analyze_page_structure(self) -> Dict[str, Any]:
        """페이지 구조 분석"""
        try:
            structure = await self.page.evaluate(
                """() => {
                return {
                    buttons: Array.from(document.querySelectorAll('button, [role="button"], input[type="button"], input[type="submit"]')).length,
                    inputs: Array.from(document.querySelectorAll('input:not([type="button"]):not([type="submit"]), textarea')).length,
                    links: Array.from(document.querySelectorAll('a[href]')).length,
                    forms: Array.from(document.querySelectorAll('form')).length,
                    images: Array.from(document.querySelectorAll('img')).length,
                    headings: {
                        h1: document.querySelectorAll('h1').length,
                        h2: document.querySelectorAll('h2').length,
                        h3: document.querySelectorAll('h3').length
                    },
                    hasModal: document.querySelector('[role="dialog"], .modal, [data-modal]') !== null,
                    hasDropdown: document.querySelector('select, [role="listbox"]') !== null,
                    hasTable: document.querySelector('table').length > 0
                }
            }"""
            )

            return structure

        except Exception as e:
            return {"error": str(e)}

    async def get_interactive_elements(self) -> Dict[str, List[Dict[str, Any]]]:
        """인터랙티브 요소 목록 추출"""
        try:
            elements = await self.page.evaluate(
                """() => {
                const getElementInfo = (el) => ({
                    tag: el.tagName.toLowerCase(),
                    text: el.textContent?.trim().substring(0, 50) || '',
                    id: el.id || '',
                    classes: Array.from(el.classList),
                    type: el.type || '',
                    placeholder: el.placeholder || '',
                    name: el.name || '',
                    visible: el.offsetWidth > 0 && el.offsetHeight > 0
                });

                return {
                    buttons: Array.from(document.querySelectorAll('button, [role="button"], input[type="button"], input[type="submit"]'))
                        .map(getElementInfo),
                    inputs: Array.from(document.querySelectorAll('input:not([type="button"]):not([type="submit"]), textarea'))
                        .map(getElementInfo),
                    links: Array.from(document.querySelectorAll('a[href]'))
                        .map(el => ({
                            ...getElementInfo(el),
                            href: el.href
                        })).slice(0, 20),  // 상위 20개만
                    selects: Array.from(document.querySelectorAll('select'))
                        .map(getElementInfo)
                };
            }"""
            )

            return elements

        except Exception as e:
            return {"error": str(e)}

    async def take_screenshot(self, filepath: Path) -> bool:
        """스크린샷 저장"""
        try:
            filepath.parent.mkdir(parents=True, exist_ok=True)
            await self.page.screenshot(path=str(filepath), full_page=True)
            return True
        except Exception as e:
            print(f"스크린샷 저장 실패: {e}")
            return False

    async def get_screenshot_base64(self) -> str:
        """스크린샷 Base64 인코딩"""
        try:
            screenshot_bytes = await self.page.screenshot(full_page=False)
            return base64.b64encode(screenshot_bytes).decode("utf-8")
        except Exception as e:
            print(f"스크린샷 생성 실패: {e}")
            return ""

    async def test_element_interactions(self, depth: str = "medium") -> List[Dict[str, Any]]:
        """요소 인터랙션 테스트

        Args:
            depth: 'quick' (상위 5개), 'medium' (상위 15개), 'deep' (모든 요소)
        """
        results = []

        # 깊이에 따른 테스트 개수 설정
        test_limits = {
            "quick": {"buttons": 5, "inputs": 3, "links": 5},
            "medium": {"buttons": 15, "inputs": 8, "links": 10},
            "deep": {"buttons": 999, "inputs": 999, "links": 30}
        }

        limits = test_limits.get(depth, test_limits["medium"])

        try:
            # 버튼 클릭 테스트
            buttons = await self.page.query_selector_all("button, [role='button'], input[type='button'], input[type='submit']")
            print(f"🔍 발견된 버튼: {len(buttons)}개, 테스트할 개수: {min(len(buttons), limits['buttons'])}개")

            for idx, button in enumerate(buttons[:limits["buttons"]]):
                try:
                    # 버튼이 보이는지 확인
                    is_visible = await button.is_visible()
                    if not is_visible:
                        continue

                    text = await button.text_content() or f"Button_{idx}"
                    text = text.strip()[:50]

                    # 클릭 전 스크린샷
                    await button.scroll_into_view_if_needed()
                    await asyncio.sleep(0.3)

                    # 클릭
                    await button.click(timeout=5000)
                    await asyncio.sleep(0.5)

                    results.append({
                        "type": "button",
                        "element": text,
                        "action": "click",
                        "success": True,
                        "error": None,
                        "index": idx
                    })
                    print(f"  ✅ 버튼 클릭 성공: {text}")

                except Exception as e:
                    error_msg = str(e)[:100]
                    results.append({
                        "type": "button",
                        "element": f"Button_{idx}",
                        "action": "click",
                        "success": False,
                        "error": error_msg,
                        "index": idx
                    })
                    print(f"  ❌ 버튼 클릭 실패 [{idx}]: {error_msg}")

            # 입력창 테스트
            inputs = await self.page.query_selector_all("input[type='text'], input[type='email'], input[type='search'], input:not([type]), textarea")
            print(f"🔍 발견된 입력창: {len(inputs)}개, 테스트할 개수: {min(len(inputs), limits['inputs'])}개")

            for idx, input_el in enumerate(inputs[:limits["inputs"]]):
                try:
                    is_visible = await input_el.is_visible()
                    if not is_visible:
                        continue

                    placeholder = await input_el.get_attribute("placeholder") or f"Input_{idx}"
                    input_type = await input_el.get_attribute("type") or "text"

                    # 입력 타입에 따라 테스트 값 설정
                    if "email" in input_type.lower() or "email" in placeholder.lower():
                        test_value = "test@example.com"
                    elif "search" in input_type.lower() or "search" in placeholder.lower():
                        test_value = "검색어 테스트"
                    else:
                        test_value = "테스트 입력"

                    await input_el.scroll_into_view_if_needed()
                    await input_el.fill(test_value)
                    await asyncio.sleep(0.3)

                    # 값 검증
                    current_value = await input_el.input_value()
                    success = current_value == test_value

                    results.append({"type": "input", "element": placeholder, "action": "fill", "success": success, "error": None if success else "Value mismatch"})

                except Exception as e:
                    results.append({"type": "input", "element": f"Input_{idx}", "action": "fill", "success": False, "error": str(e)})

        except Exception as e:
            results.append({"type": "general", "element": "test_suite", "action": "run", "success": False, "error": str(e)})

        return results

    def get_logs(self) -> Dict[str, Any]:
        """수집된 로그 반환"""
        return {"console": self.console_logs, "network": self.network_logs}
