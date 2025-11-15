"""Cron 스케줄러 - 자동 테스트 실행"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import List

from croniter import croniter

from config.settings import settings
from runner.github_pusher import GitHubPusher
from runner.test_engine import TestEngine


class TestScheduler:
    """자동 테스트 스케줄러"""

    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.urls: List[str] = []
        self.cron_expression = settings.auto_test_cron
        self.enabled = settings.auto_test_enabled
        self.load_config()

    def load_config(self):
        """설정 파일 로드"""
        if self.config_path.exists():
            try:
                config = json.loads(self.config_path.read_text(encoding="utf-8"))
                self.urls = config.get("urls", [])
                self.cron_expression = config.get("cron", settings.auto_test_cron)
                self.enabled = config.get("enabled", settings.auto_test_enabled)
                print(f"스케줄러 설정 로드: {len(self.urls)}개 URL")
            except Exception as e:
                print(f"설정 파일 로드 실패: {e}")

    def get_next_run_time(self) -> datetime:
        """다음 실행 시간 계산"""
        cron = croniter(self.cron_expression, datetime.now())
        return cron.get_next(datetime)

    async def run_scheduled_tests(self):
        """스케줄된 테스트 실행"""
        if not self.urls:
            print("테스트할 URL이 없습니다")
            return

        print(f"\n{'='*80}")
        print(f"자동 테스트 실행: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"대상 URL: {len(self.urls)}개")
        print(f"{'='*80}\n")

        engine = TestEngine(test_depth="medium")

        report_paths = []

        for url in self.urls:
            try:
                result = await engine.run_test(url, save_screenshots=True, save_report=True)

                if result.get("status") == "completed" and result.get("report_path"):
                    report_paths.append(Path(result["report_path"]))
                    print(f"✅ {url}: 테스트 완료")
                else:
                    print(f"❌ {url}: 테스트 실패")

                await asyncio.sleep(2)  # 서버 부하 방지

            except Exception as e:
                print(f"❌ {url}: 에러 - {e}")

        # GitHub 푸시 (설정되어 있을 경우)
        if settings.github_token and settings.github_repo and report_paths:
            try:
                pusher = GitHubPusher()
                success = pusher.push_multiple(report_paths, commit_message=f"자동 테스트 리포트 {len(report_paths)}개 생성: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

                if success:
                    print(f"\n✅ GitHub 푸시 성공: {len(report_paths)}개 리포트")

            except Exception as e:
                print(f"\n❌ GitHub 푸시 실패: {e}")

        print(f"\n{'='*80}")
        print(f"자동 테스트 완료: {len(report_paths)}/{len(self.urls)} 성공")
        print(f"다음 실행: {self.get_next_run_time().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}\n")

    async def start(self):
        """스케줄러 시작"""
        if not self.enabled:
            print("스케줄러가 비활성화되어 있습니다")
            return

        print(f"스케줄러 시작: {self.cron_expression}")
        print(f"다음 실행: {self.get_next_run_time().strftime('%Y-%m-%d %H:%M:%S')}")

        while True:
            now = datetime.now()
            next_run = self.get_next_run_time()
            wait_seconds = (next_run - now).total_seconds()

            if wait_seconds > 0:
                print(f"대기 중... {wait_seconds:.0f}초 후 실행")
                await asyncio.sleep(wait_seconds)

            # 테스트 실행
            await self.run_scheduled_tests()


# CLI 실행
async def main():
    """메인 함수"""
    config_path = settings.base_dir / "config" / "scheduler_config.json"

    # 기본 설정 파일 생성
    if not config_path.exists():
        default_config = {"enabled": False, "cron": "0 2 * * *", "urls": ["http://192.168.1.3:9102/", "http://example.com"]}

        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps(default_config, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"기본 설정 파일 생성: {config_path}")

    scheduler = TestScheduler(config_path)
    await scheduler.start()


if __name__ == "__main__":
    asyncio.run(main())
