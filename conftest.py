"""pytest 共享 fixtures"""

import pytest
from github_api_client import GitHubAPIClient


@pytest.fixture(scope="module")
def client():
    """创建 GitHubAPIClient 实例，模块级别复用"""
    api_client = GitHubAPIClient()
    yield api_client
    api_client.close()


# ---------- 用户信息测试数据 ----------
# 参数化：验证不同用户名的 API 返回结果
USER_TEST_DATA = [
    # (username, expected_field, description)
    ("torvalds", "login", "Linux 内核创始人 Linus Torvalds"),
    ("gvanrossum", "login", "Python 语言之父 Guido van Rossum"),
    ("yyx990803", "login", "Vue.js 作者 Evan You"),
]


# ---------- 仓库信息测试数据 ----------
REPO_TEST_DATA = [
    # (owner, repo, description)
    ("torvalds", "linux", "Linux 内核仓库"),
    ("python", "cpython", "CPython 官方仓库"),
    ("vuejs", "vue", "Vue.js 前端框架仓库"),
]


# ---------- 无效请求测试数据 ----------
INVALID_USER_DATA = [
    ("this_user_does_not_exist_12345_xyz", 404, "不存在的用户名"),
]

INVALID_REPO_DATA = [
    ("torvalds", "this_repo_does_not_exist_12345_xyz", 404, "不存在的仓库名"),
]