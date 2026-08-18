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