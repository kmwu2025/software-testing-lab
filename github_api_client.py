"""
GitHub REST API 客户端封装
目标：封装对 GitHub REST API v3 的调用，供 pytest 测试使用
"""

import requests
import time
from typing import Optional, Dict, Any, List

BASE_URL = "https://api.github.com"
MAX_RETRIES = 3
RETRY_DELAY = 2  # 基础重试间隔（秒）


class GitHubAPIClient:
    """GitHub API 客户端，封装常用的 RESTful 接口调用"""

    def __init__(self, base_url: str = BASE_URL, timeout: int = 20):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "pytest-service-unit-test/1.0"
        })

    @staticmethod
    def _safe_json(response) -> Optional[Dict[str, Any]]:
        """安全解析 JSON，避免空响应或超时导致的 JSONDecodeError"""
        try:
            return response.json()
        except Exception:
            return {"error": "Failed to parse JSON response",
                    "text": response.text[:200]}

    def _request(self, url: str) -> Dict[str, Any]:
        """统一请求封装，处理网络异常，支持自动重试"""
        last_error = None
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                return {
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "body": self._safe_json(response) if response.status_code == 200 else None,
                    "error": self._safe_json(response) if response.status_code != 200 else None
                }
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    # 指数退避策略：第 i 次重试等待 2^(i+1) 秒
                    wait_time = RETRY_DELAY ** (attempt + 1)
                    time.sleep(wait_time)
        return {
            "status_code": None,
            "headers": {},
            "body": None,
            "error": {"message": f"Request failed after {self.max_retries} retries: {str(last_error)}"}
        }

    def get_user(self, username: str) -> Dict[str, Any]:
        """获取 GitHub 用户信息
        GET /users/{username}
        """
        url = f"{self.base_url}/users/{username}"
        return self._request(url)

    def get_user_repos(self, username: str) -> Dict[str, Any]:
        """获取用户仓库列表
        GET /users/{username}/repos
        """
        url = f"{self.base_url}/users/{username}/repos"
        return self._request(url)

    def get_repo(self, owner: str, repo: str) -> Dict[str, Any]:
        """获取仓库详细信息
        GET /repos/{owner}/{repo}
        """
        url = f"{self.base_url}/repos/{owner}/{repo}"
        return self._request(url)

    def close(self):
        """关闭会话"""
        self.session.close()