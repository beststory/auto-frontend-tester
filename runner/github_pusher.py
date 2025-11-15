"""GitHub 자동 푸시 모듈"""

from datetime import datetime
from pathlib import Path
from typing import Optional

import git
from git import Repo

from config.settings import settings


class GitHubPusher:
    """GitHub 자동 푸시 클래스"""

    def __init__(self, repo_path: Optional[Path] = None, token: Optional[str] = None, repo_url: Optional[str] = None, branch: str = "main"):
        self.repo_path = repo_path or settings.base_dir
        self.token = token or settings.github_token
        self.repo_url = repo_url or settings.github_repo
        self.branch = branch or settings.github_branch

        if not self.token or not self.repo_url:
            raise ValueError("GitHub 토큰과 리포지토리 URL이 필요합니다")

        # 인증 URL 생성
        if self.token and self.repo_url:
            if self.repo_url.startswith("https://github.com/"):
                repo_name = self.repo_url.replace("https://github.com/", "")
                self.auth_url = f"https://{self.token}@github.com/{repo_name}"
            else:
                self.auth_url = self.repo_url

    def init_repo(self) -> Repo:
        """Git 리포지토리 초기화 또는 열기"""
        try:
            repo = Repo(self.repo_path)
            return repo
        except git.exc.InvalidGitRepositoryError:
            # Git 리포지토리가 아닌 경우 초기화
            repo = Repo.init(self.repo_path)
            return repo

    def push_report(self, report_path: Path, commit_message: Optional[str] = None) -> bool:
        """리포트 파일 푸시"""
        try:
            repo = self.init_repo()

            # Remote 설정
            try:
                origin = repo.remote("origin")
                origin.set_url(self.auth_url)
            except ValueError:
                origin = repo.create_remote("origin", self.auth_url)

            # 파일 추가
            repo.index.add([str(report_path.relative_to(self.repo_path))])

            # 커밋
            if not commit_message:
                commit_message = f"테스트 리포트 자동 생성: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

            repo.index.commit(commit_message)

            # 푸시
            origin.push(refspec=f"{self.branch}:{self.branch}")

            print(f"GitHub 푸시 성공: {report_path.name}")
            return True

        except Exception as e:
            print(f"GitHub 푸시 실패: {e}")
            return False

    def push_multiple(self, file_paths: list[Path], commit_message: Optional[str] = None) -> bool:
        """여러 파일 푸시"""
        try:
            repo = self.init_repo()

            # Remote 설정
            try:
                origin = repo.remote("origin")
                origin.set_url(self.auth_url)
            except ValueError:
                origin = repo.create_remote("origin", self.auth_url)

            # 파일들 추가
            relative_paths = [str(p.relative_to(self.repo_path)) for p in file_paths]
            repo.index.add(relative_paths)

            # 커밋
            if not commit_message:
                commit_message = f"테스트 리포트 {len(file_paths)}개 자동 생성: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

            repo.index.commit(commit_message)

            # 푸시
            origin.push(refspec=f"{self.branch}:{self.branch}")

            print(f"GitHub 푸시 성공: {len(file_paths)}개 파일")
            return True

        except Exception as e:
            print(f"GitHub 푸시 실패: {e}")
            return False
