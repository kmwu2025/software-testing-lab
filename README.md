# Software Testing Lab — 服务单元测试

基于 pytest 的 GitHub REST API v3 微服务单元测试项目。

## 测试接口
- GET /users/{username} — 获取用户信息
- GET /users/{username}/repos — 获取用户仓库列表
- GET /repos/{owner}/{repo} — 获取仓库详情

## 运行测试
```bash
pip install -r requirements.txt
pytest test_github_api.py -v
```

## CI/CD
通过 GitHub Actions 自动运行测试，每次 push 和 pull request 触发。

## 测试覆盖
- 正常场景：3 个公开接口的参数化验证（3 组用户 × 3 组仓库）
- 异常场景：不存在的用户/仓库返回 404
- 边界场景：响应体结构完整性、Content-Type 格式验证
- 共计 30 个测试用例