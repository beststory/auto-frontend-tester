"""설정 관리 모듈"""

import os
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """애플리케이션 설정"""

    # AI Engine Configuration
    ai_provider: Literal["anthropic", "openai", "ollama"] = "anthropic"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"

    # Server Configuration
    server_host: str = "192.168.1.3"
    server_port: int = 9104
    debug: bool = True

    # Test Configuration
    default_test_depth: Literal["quick", "medium", "deep"] = "medium"
    default_timeout: int = 30000
    headless: bool = True
    save_screenshots: bool = True
    save_videos: bool = False

    # GitHub Integration
    github_token: str = ""
    github_repo: str = ""
    github_branch: str = "main"

    # Directories
    base_dir: Path = Path(__file__).parent.parent
    report_dir: Path = base_dir / "reports"
    screenshot_dir: Path = base_dir / "screenshots"
    video_dir: Path = base_dir / "videos"

    # Cron Schedule
    auto_test_enabled: bool = False
    auto_test_cron: str = "0 2 * * *"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 디렉토리 생성
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.video_dir.mkdir(parents=True, exist_ok=True)


# 전역 설정 인스턴스
settings = Settings()
