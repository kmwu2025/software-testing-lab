"""
GitHub REST API 客户端封装
目标：封装对 GitHub REST API v3 的调用，供 pytest 测试使用
"""

import requests
from typing import Optional, Dict, Any, List

# ========== 常量定义 ==========
BASE_URL = "https://api.github.com"
DEFAULT_TIMEOUT = 20

# HTTP 状态码
HTTP_OK = 200
HTTP_NOT_FOUND = 404

# API 路径
ENDPOINT_USER = "/users/{username}"
ENDPOINT_USER_REPOS = "/users/{username}/repos"
ENDPOINT_REPO = "/repos/{owner}/{repo}"

# 请求头
HEADER_ACCEPT = "application/vnd.github.v3+json"
HEADER_USER_AGENT = "pytest-service-unit-test/1.0"
HEADER_CONTENT_TYPE = "Content-Type"

# 响应字段
FIELD_STATUS_CODE = "status_code"
FIELD_HEADERS = "headers"
FIELD_BODY = "body"
FIELD_ERROR = "error"
FIELD_MESSAGE = "message"


class GitHubAPIClient:
    """GitHub API 客户端，封装常用的 RESTful 接口调用"""

    def __init__(self, base_url: str = BASE_URL, timeout: int = DEFAULT_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": HEADER_ACCEPT,
            "User-Agent": HEADER_USER_AGENT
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
        """统一请求封装，处理网络异常"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            return {
                FIELD_STATUS_CODE: response.status_code,
                FIELD_HEADERS: dict(response.headers),
                FIELD_BODY: self._safe_json(response) if response.status_code == HTTP_OK else None,
                FIELD_ERROR: self._safe_json(response) if response.status_code != HTTP_OK else None
            }
        except requests.exceptions.Timeout:
            return {
                FIELD_STATUS_CODE: None,
                FIELD_HEADERS: {},
                FIELD_BODY: None,
                FIELD_ERROR: {FIELD_MESSAGE: "Request timed out"}
            }
        except requests.exceptions.ConnectionError as e:
            return {
                FIELD_STATUS_CODE: None,
                FIELD_HEADERS: {},
                FIELD_BODY: None,
                FIELD_ERROR: {FIELD_MESSAGE: f"Connection error: {str(e)}"}
            }

    def get_user(self, username: str) -> Dict[str, Any]:
        """获取 GitHub 用户信息
        GET /users/{username}
        """
        url = f"{self.base_url}{ENDPOINT_USER.format(username=username)}"
        return self._request(url)

    def get_user_repos(self, username: str) -> Dict[str, Any]:
        """获取用户仓库列表
        GET /users/{username}/repos
        """
        url = f"{self.base_url}{ENDPOINT_USER_REPOS.format(username=username)}"
        return self._request(url)

    def get_repo(self, owner: str, repo: str) -> Dict[str, Any]:
        """获取仓库详细信息
        GET /repos/{owner}/{repo}
        """
        url = f"{self.base_url}{ENDPOINT_REPO.format(owner=owner, repo=repo)}"
        return self._request(url)

    def close(self):
        """关闭会话"""
        self.session.close()