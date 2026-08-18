"""
GitHub REST API 客户端封装
目标：封装对 GitHub REST API v3 的调用，供 pytest 测试使用
"""

import requests
import time
from typing import Optional, Dict, Any, List

BASE_URL = "https://api.github.com"


class GitHubAPIClient:
    """GitHub API 客户端，封装常用的 RESTful 接口调用"""

    def __init__(self, base_url: str = BASE_URL, timeout: int = 20, cache_ttl: int = 300):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.cache_ttl = cache_ttl
        self._cache: Dict[str, tuple] = {}
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "pytest-service-unit-test/1.0"
        })

    def _get_from_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """从缓存中获取数据，如果过期则返回 None"""
        if cache_key in self._cache:
            cached_data, timestamp = self._cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                return cached_data
        return None

    def _set_cache(self, cache_key: str, data: Dict[str, Any]):
        """将数据存入缓存"""
        self._cache[cache_key] = (data, time.time())

    @staticmethod
    def _safe_json(response) -> Optional[Dict[str, Any]]:
        """安全解析 JSON，避免空响应或超时导致的 JSONDecodeError"""
        try:
            return response.json()
        except Exception:
            return {"error": "Failed to parse JSON response",
                    "text": response.text[:200]}

    def _request(self, url: str) -> Dict[str, Any]:
        """统一请求封装，处理网络异常，支持缓存"""
        # 先尝试从缓存获取
        cached = self._get_from_cache(url)
        if cached is not None:
            return cached

        try:
            response = self.session.get(url, timeout=self.timeout)
            result = {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": self._safe_json(response) if response.status_code == 200 else None,
                "error": self._safe_json(response) if response.status_code != 200 else None
            }
            # 成功请求缓存结果
            if response.status_code == 200:
                self._set_cache(url, result)
            return result
        except requests.exceptions.Timeout:
            return {
                "status_code": None,
                "headers": {},
                "body": None,
                "error": {"message": "Request timed out"}
            }
        except requests.exceptions.ConnectionError as e:
            return {
                "status_code": None,
                "headers": {},
                "body": None,
                "error": {"message": f"Connection error: {str(e)}"}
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