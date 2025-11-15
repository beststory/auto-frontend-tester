"""AI 엔진 모듈 - 테스트 분석 및 리포트 생성"""

import json
from pathlib import Path
from typing import Any, Dict, Literal, Optional

from anthropic import Anthropic
from openai import OpenAI


class AIEngine:
    """AI 기반 테스트 분석 및 리포트 생성"""

    def __init__(self, provider: Literal["anthropic", "openai", "ollama"] = "anthropic", api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.provider = provider
        self.api_key = api_key
        self.base_url = base_url

        if provider == "anthropic":
            self.client = Anthropic(api_key=api_key)
            self.model = "claude-sonnet-4-5-20250929"
        elif provider == "openai":
            self.client = OpenAI(api_key=api_key)
            self.model = "gpt-4o"
        elif provider == "ollama":
            self.client = OpenAI(base_url=base_url or "http://localhost:11434/v1", api_key="ollama")
            self.model = "llama3.2"

    def load_prompt_template(self, template_path: Path) -> str:
        """프롬프트 템플릿 로드"""
        try:
            return template_path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"프롬프트 템플릿 로드 실패: {e}")
            return ""

    def format_prompt(self, template: str, **kwargs) -> str:
        """프롬프트 템플릿 포맷팅"""
        try:
            return template.format(**kwargs)
        except Exception as e:
            print(f"프롬프트 포맷팅 실패: {e}")
            return template

    async def generate_test_report(self, url: str, page_info: Dict[str, Any], structure: Dict[str, Any], elements: Dict[str, Any], test_results: list, logs: Dict[str, Any], screenshot_base64: str = "") -> str:
        """AI 기반 테스트 리포트 생성"""

        # 프롬프트 템플릿 로드
        template_path = Path(__file__).parent.parent / "prompts" / "test_prompt.txt"
        template = self.load_prompt_template(template_path)

        # 데이터 포맷팅
        page_structure = json.dumps(structure, indent=2, ensure_ascii=False)
        test_results_str = json.dumps(test_results, indent=2, ensure_ascii=False)
        console_logs = "\n".join(logs.get("console", [])[:20])  # 최근 20개
        network_logs = json.dumps(logs.get("network", [])[:20], indent=2, ensure_ascii=False)  # 최근 20개

        # 프롬프트 생성
        prompt = self.format_prompt(
            template,
            url=url,
            title=page_info.get("title", "Unknown"),
            buttons=structure.get("buttons", 0),
            inputs=structure.get("inputs", 0),
            links=structure.get("links", 0),
            page_structure=page_structure,
            test_results=test_results_str,
            network_logs=network_logs,
            console_logs=console_logs or "로그 없음",
        )

        # AI 호출
        try:
            if self.provider == "anthropic":
                message_content = [{"type": "text", "text": prompt}]

                # 스크린샷 추가
                if screenshot_base64:
                    message_content.insert(0, {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": screenshot_base64}})

                response = self.client.messages.create(model=self.model, max_tokens=16000, temperature=0.3, messages=[{"role": "user", "content": message_content}])

                return response.content[0].text

            elif self.provider == "openai":
                messages = [{"role": "system", "content": "당신은 전문 QA 엔지니어입니다. 웹 페이지 테스트 결과를 분석하고 상세한 마크다운 리포트를 생성합니다."}, {"role": "user", "content": prompt}]

                # 스크린샷 추가
                if screenshot_base64:
                    messages[1]["content"] = [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{screenshot_base64}"}}]

                response = self.client.chat.completions.create(model=self.model, messages=messages, max_tokens=16000, temperature=0.3)

                return response.choices[0].message.content

            elif self.provider == "ollama":
                response = self.client.chat.completions.create(model=self.model, messages=[{"role": "system", "content": "당신은 전문 QA 엔지니어입니다."}, {"role": "user", "content": prompt}], max_tokens=16000, temperature=0.3)

                return response.choices[0].message.content

        except Exception as e:
            return f"# 테스트 리포트 생성 실패\n\n**에러**: {str(e)}\n\n## 수집된 데이터\n\n```json\n{json.dumps({'url': url, 'structure': structure, 'test_results': test_results}, indent=2, ensure_ascii=False)}\n```"

    async def analyze_page_intent(self, url: str, title: str, structure: Dict[str, Any]) -> Dict[str, Any]:
        """페이지 의도 분석 (어떤 타입의 페이지인지)"""
        prompt = f"""다음 웹 페이지의 주요 목적과 타입을 분석하세요:

URL: {url}
제목: {title}
구조: {json.dumps(structure, indent=2, ensure_ascii=False)}

다음 형식의 JSON으로 응답하세요:
{{
    "page_type": "landing/dashboard/form/catalog/detail/auth 중 하나",
    "primary_purpose": "페이지의 주요 목적 한 문장",
    "key_features": ["주요 기능 1", "주요 기능 2", ...],
    "test_focus": ["테스트 집중 영역 1", "영역 2", ...]
}}
"""

        try:
            if self.provider == "anthropic":
                response = self.client.messages.create(model=self.model, max_tokens=1000, temperature=0.2, messages=[{"role": "user", "content": prompt}])
                content = response.content[0].text

            elif self.provider in ["openai", "ollama"]:
                response = self.client.chat.completions.create(model=self.model, messages=[{"role": "user", "content": prompt}], max_tokens=1000, temperature=0.2)
                content = response.choices[0].message.content

            # JSON 파싱
            return json.loads(content)

        except Exception as e:
            return {"page_type": "unknown", "primary_purpose": "분석 실패", "key_features": [], "test_focus": [], "error": str(e)}
