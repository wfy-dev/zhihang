# 职航系统接口自动化测试

## 📋 概述

本目录包含职航系统的接口自动化测试代码，使用 **pytest + requests** 框架编写。

## 🛠️ 技术栈

- **测试框架**: pytest 7.4.3
- **HTTP客户端**: requests 2.31.0
- **报告生成**: pytest-html 4.1.1
- **Python版本**: 3.11+

## 📁 目录结构

```
tests/api/
├── conftest.py          # 测试配置和fixture
├── utils.py             # 工具类（APIClient, AuthHelper）
├── pytest.ini           # pytest配置文件
├── requirements.txt     # Python依赖
├── test_auth.py         # 用户认证模块测试
├── test_resume.py       # 简历管理模块测试
├── test_job.py          # 岗位管理模块测试
├── test_data/           # 测试数据文件
│   └── test_resume.pdf  # 测试用PDF简历
└── reports/             # 测试报告输出目录
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd tests/api
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件或设置环境变量：

```bash
# API基础URL
API_BASE_URL=http://127.0.0.1:8080/api

# 测试账号
JOBSEEKER_USERNAME=test_user
JOBSEEKER_PASSWORD=Test@123

HR_USERNAME=hr_user
HR_PASSWORD=Test@123

ADMIN_USERNAME=admin_user
ADMIN_PASSWORD=Admin@123
```

### 3. 启动被测服务

确保职航系统的API网关已启动：

```bash
# 在项目根目录执行
cd apps/api-gateway
python -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

### 4. 运行测试

#### 运行所有测试

```bash
cd tests/api
pytest -v
```

#### 运行指定模块测试

```bash
# 只运行认证测试
pytest test_auth.py -v

# 只运行简历测试
pytest test_resume.py -v

# 只运行岗位测试
pytest test_job.py -v
```

#### 生成HTML报告

```bash
pytest -v --html=reports/test_report.html --self-contained-html
```

#### 运行冒烟测试

```bash
pytest -v -m smoke
```

## 📊 测试用例说明

### 用户认证模块 (test_auth.py)

| 用例编号 | 测试场景 | 优先级 |
|---------|---------|-------|
| TC-REG-001 | 使用有效数据注册新用户 | P0 |
| TC-REG-002 | 重复用户名注册应失败 | P1 |
| TC-REG-003 | 弱密码注册应失败 | P1 |
| TC-REG-004 | 缺少必填字段应失败 | P1 |
| TC-LOGIN-001 | 使用正确凭据登录 | P0 |
| TC-LOGIN-002 | 错误密码登录应失败 | P0 |
| TC-LOGIN-003 | 不存在的用户登录应失败 | P1 |
| TC-LOGIN-004 | 登录响应应包含Token | P0 |
| TC-TOKEN-001 | 使用有效Token访问受保护端点 | P0 |
| TC-TOKEN-002 | 无Token访问受保护端点应失败 | P0 |
| TC-TOKEN-003 | 无效Token访问应失败 | P1 |
| TC-PERM-001 | 求职者不能访问HR端点 | P0 |
| TC-PERM-002 | HR不能访问Admin端点 | P0 |

### 简历管理模块 (test_resume.py)

| 用例编号 | 测试场景 | 优先级 |
|---------|---------|-------|
| TC-RES-UPLOAD-001 | 上传有效的PDF简历 | P0 |
| TC-RES-UPLOAD-002 | 未登录上传简历应失败 | P0 |
| TC-RES-UPLOAD-003 | 上传非PDF文件应失败 | P1 |
| TC-RES-QUERY-001 | 获取简历列表 | P0 |
| TC-RES-QUERY-002 | 获取简历详情 | P0 |
| TC-RES-QUERY-003 | 查询不存在的简历应失败 | P1 |
| TC-RES-PARSE-001 | 解析简历 | P0 |
| TC-RES-PARSE-002 | 解析不存在的简历应失败 | P1 |
| TC-RES-DELETE-001 | 删除简历 | P1 |
| TC-RES-DELETE-002 | 删除不存在的简历应失败 | P2 |

### 岗位管理模块 (test_job.py)

| 用例编号 | 测试场景 | 优先级 |
|---------|---------|-------|
| TC-JOB-SEARCH-001 | 关键词搜索岗位 | P0 |
| TC-JOB-SEARCH-002 | 多条件筛选岗位 | P0 |
| TC-JOB-SEARCH-003 | 岗位列表分页 | P1 |
| TC-JOB-SEARCH-004 | 搜索无结果 | P2 |
| TC-JOB-DETAIL-001 | 获取岗位详情 | P0 |
| TC-JOB-DETAIL-002 | 获取不存在的岗位应失败 | P1 |
| TC-JOB-APPLY-001 | 投递简历 | P0 |
| TC-JOB-APPLY-002 | 重复投递同一岗位应失败 | P1 |
| TC-JOB-APPLY-003 | 无简历时投递应失败 | P2 |
| TC-JOB-FAV-001 | 收藏岗位 | P1 |
| TC-JOB-FAV-002 | 获取收藏列表 | P1 |
| TC-JOB-FAV-003 | 取消收藏 | P2 |

## 🔍 查看测试报告

测试完成后，在浏览器中打开报告：

```bash
# Windows
start reports/test_report.html

# macOS
open reports/test_report.html

# Linux
xdg-open reports/test_report.html
```

## ⚙️ 高级用法

### 并行执行测试

```bash
pip install pytest-xdist
pytest -n auto -v
```

### 失败重跑

```bash
pip install pytest-rerunfailures
pytest --reruns 3 --reruns-delay 2 -v
```

### 详细输出

```bash
pytest -vv -s
```

### 只运行失败的测试

```bash
pip install pytest-last-failed
pytest --lf -v
```

## 🐛 常见问题

### Q1: 测试失败，提示连接被拒绝

**A:** 确保API网关服务已启动，并且端口8080可访问。

```bash
# 检查服务是否运行
curl http://127.0.0.1:8080/api/health
```

### Q2: 测试失败，提示401 Unauthorized

**A:** 检查测试账号配置是否正确，确保账号已存在于数据库中。

### Q3: 如何添加新的测试用例？

**A:** 
1. 在对应的测试文件中添加新的测试方法
2. 方法名以 `test_` 开头
3. 使用断言验证预期结果
4. 添加清晰的文档字符串说明测试场景

示例：

```python
def test_new_feature(self, api_client):
    """TC-NEW-001: 测试新功能"""
    response = api_client.get("/new-feature", expected_status=200)
    assert response.json()["code"] == 200
    print("✅ 新功能测试通过")
```

## 📝 注意事项

1. **测试数据隔离**: 测试不应修改生产数据，建议使用测试环境
2. **测试顺序**: pytest默认按字母顺序执行，不要依赖测试执行顺序
3. **清理数据**: 测试创建的临时数据应在测试结束后清理
4. **超时设置**: 网络请求应设置合理的超时时间，避免无限等待

## 📞 联系方式

如有问题，请联系测试团队或提交Issue。

---

**最后更新**: 2026-06-21
