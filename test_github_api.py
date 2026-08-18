"""
服务单元测试 — GitHub REST API v3 接口测试
使用 pytest 框架，对公开的 GitHub RESTful 微服务接口进行单元测试

测试内容：
1. 获取用户信息（GET /users/{username}）
2. 获取用户仓库列表（GET /users/{username}/repos）
3. 获取仓库详情（GET /repos/{owner}/{repo}）
4. 异常/边界场景测试
"""

import pytest
from conftest import (
    USER_TEST_DATA,
    REPO_TEST_DATA,
    INVALID_USER_DATA,
    INVALID_REPO_DATA,
)


# ============================================================
# 测试1：获取用户信息 — 参数化多用户验证
# ============================================================
class TestGetUser:
    """测试 GET /users/{username} 接口"""

    @pytest.mark.parametrize("username,expected_field,description", USER_TEST_DATA)
    def test_get_user_status_code(self, client, username, expected_field, description):
        """
        验证：请求成功返回 200 状态码
        """
        result = client.get_user(username)
        assert result["status_code"] == 200, (
            f"[{description}] 期望 200，实际 {result['status_code']}，"
            f"错误信息: {result.get('error')}"
        )

    @pytest.mark.parametrize("username,expected_field,description", USER_TEST_DATA)
    def test_get_user_response_structure(self, client, username, expected_field, description):
        """
        验证：响应体包含关键字段（login, id, type 等）
        """
        result = client.get_user(username)
        assert result["status_code"] == 200
        body = result["body"]
        # 验证必要字段存在
        for field in ["login", "id", "type", "html_url"]:
            assert field in body, (
                f"[{description}] 响应缺失字段 '{field}'"
            )

    @pytest.mark.parametrize("username,expected_field,description", USER_TEST_DATA)
    def test_get_user_login_match(self, client, username, expected_field, description):
        """
        验证：返回的 login 字段与请求的用户名一致
        """
        result = client.get_user(username)
        assert result["status_code"] == 200
        assert result["body"]["login"].lower() == username.lower(), (
            f"[{description}] login 不匹配: 期望 '{username}', "
            f"实际 '{result['body']['login']}'"
        )

    @pytest.mark.parametrize("username,expected_field,description", USER_TEST_DATA)
    def test_get_user_content_type(self, client, username, expected_field, description):
        """
        验证：响应 Content-Type 为 application/json
        """
        result = client.get_user(username)
        assert result["status_code"] == 200
        content_type = result["headers"].get("Content-Type", "")
        assert "application/json" in content_type, (
            f"[{description}] Content-Type 不正确: {content_type}"
        )


# ============================================================
# 测试2：获取用户仓库列表 — 参数化
# ============================================================
class TestGetUserRepos:
    """测试 GET /users/{username}/repos 接口"""

    @pytest.mark.parametrize("username,expected_field,description", USER_TEST_DATA)
    def test_get_user_repos_status_code(self, client, username, expected_field, description):
        """
        验证：请求用户仓库列表返回 200
        """
        result = client.get_user_repos(username)
        assert result["status_code"] == 200, (
            f"[{description}] 期望 200，实际 {result['status_code']}"
        )

    @pytest.mark.parametrize("username,expected_field,description", USER_TEST_DATA)
    def test_get_user_repos_is_list(self, client, username, expected_field, description):
        """
        验证：返回的仓库列表为 list 类型，且每个元素包含必要字段
        """
        result = client.get_user_repos(username)
        assert result["status_code"] == 200
        body = result["body"]
        assert isinstance(body, list), (
            f"[{description}] 期望返回 list，实际 {type(body).__name__}"
        )
        if len(body) > 0:
            repo = body[0]
            for field in ["name", "full_name", "html_url", "description"]:
                assert field in repo, (
                    f"[{description}] 仓库元素缺失字段 '{field}'"
                )


# ============================================================
# 测试3：获取仓库详情 — 参数化
# ============================================================
class TestGetRepo:
    """测试 GET /repos/{owner}/{repo} 接口"""

    @pytest.mark.parametrize("owner,repo,description", REPO_TEST_DATA)
    def test_get_repo_status_code(self, client, owner, repo, description):
        """
        验证：请求仓库详情返回 200
        """
        result = client.get_repo(owner, repo)
        assert result["status_code"] == 200, (
            f"[{description}] 期望 200，实际 {result['status_code']}，"
            f"错误: {result.get('error')}"
        )

    @pytest.mark.parametrize("owner,repo,description", REPO_TEST_DATA)
    def test_get_repo_structure(self, client, owner, repo, description):
        """
        验证：仓库详情包含必要字段（name, full_name, stargazers_count 等）
        """
        result = client.get_repo(owner, repo)
        assert result["status_code"] == 200
        body = result["body"]
        required_fields = [
            "name", "full_name", "stargazers_count",
            "forks_count", "open_issues_count", "language"
        ]
        for field in required_fields:
            assert field in body, (
                f"[{description}] 响应缺失字段 '{field}'"
            )

    @pytest.mark.parametrize("owner,repo,description", REPO_TEST_DATA)
    def test_get_repo_name_match(self, client, owner, repo, description):
        """
        验证：返回的仓库名与请求一致
        """
        result = client.get_repo(owner, repo)
        assert result["status_code"] == 200
        assert result["body"]["name"].lower() == repo.lower(), (
            f"[{description}] 仓库名不匹配: 期望 '{repo}', "
            f"实际 '{result['body']['name']}'"
        )


# ============================================================
# 测试4：异常/边界场景
# ============================================================
class TestErrorHandling:
    """测试 API 的错误处理能力"""

    @pytest.mark.parametrize("username,expected_status,description", INVALID_USER_DATA)
    def test_get_user_not_found(self, client, username, expected_status, description):
        """
        验证：请求不存在的用户返回 404
        """
        result = client.get_user(username)
        assert result["status_code"] == expected_status, (
            f"[{description}] 期望 {expected_status}，实际 {result['status_code']}"
        )
        error = result.get("error", {})
        assert "message" in error, "错误响应应包含 message 字段"

    @pytest.mark.parametrize("owner,repo,expected_status,description", INVALID_REPO_DATA)
    def test_get_repo_not_found(self, client, owner, repo, expected_status, description):
        """
        验证：请求不存在的仓库返回 404
        """
        result = client.get_repo(owner, repo)
        assert result["status_code"] == expected_status, (
            f"[{description}] 期望 {expected_status}，实际 {result['status_code']}"
        )
        error = result.get("error", {})
        assert "message" in error, "错误响应应包含 message 字段"


# ============================================================
# 测试5：服务接口单元测试 vs 类方法单元测试的共性与差别
# ============================================================
class TestComparison:
    """
    通过实际测试体会服务接口单元测试与类方法级别单元测试的共性与差别：

    共性：
    1. 都需要断言（assert）来验证预期结果
    2. 都支持参数化以覆盖更多测试场景
    3. 都遵循 AAA 模式（Arrange-Act-Assert）
    4. 都可用于持续集成流程

    差别：
    1. 服务接口测试依赖网络，具有不确定性（延迟、服务不可用）
    2. 服务接口测试需要处理 HTTP 状态码、响应头等协议层内容
    3. 服务接口测试的 mock/stub 更为复杂（需模拟 HTTP 服务）
    4. 类方法测试更快、更稳定，服务接口测试受外部因素影响
    """

    def test_local_vs_remote_comparison_summary(self):
        """
        总结对比：此测试用例展示类方法级别测试的模式（纯本地，
        不依赖网络），与上述服务接口测试形成对比
        
        """
        # 模拟一个纯本地类方法测试 — 验证逻辑不依赖外部服务
        class Calculator:
            def add(self, a: int, b: int) -> int:
                return a + b

        calc = Calculator()

        # 类方法级别测试：快速、稳定、无网络依赖
        assert calc.add(2, 3) == 5
        assert calc.add(-1, 1) == 0
        assert calc.add(0, 0) == 0

        # 对比说明：
        # - 此处无需网络，执行速度极快（< 1ms）
        # - 而上述 GitHub API 测试依赖网络，单次耗时数百毫秒
        # - 类方法测试完全可控，服务接口测试受外部服务状态影响
        # - 但服务接口测试能覆盖真实集成场景，这是类方法测试无法替代的