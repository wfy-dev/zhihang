# 职航系统接口自动化测试 - 执行指南

## 📋 前置条件

### 1. Python环境
- ✅ Python 3.11+ 已安装
- ✅ pytest、requests等依赖已安装（运行 `pip install -r requirements.txt`）

### 2. API服务启动
**必须先启动API网关服务！**

```powershell
# 在项目根目录执行
cd "d:\课程\2025_2026\私有云\zhihang"
.\scripts\start_api_gateway.bat
```

等待看到以下提示表示服务启动成功：
```
========================================
  API Gateway 启动成功！
  访问地址: http://127.0.0.1:8080
  API文档:  http://127.0.0.1:8080/docs
========================================
```

**保持此窗口开启，不要关闭！**

---

## 🚀 快速开始（推荐流程）

### 步骤1：初始化测试数据

在新的PowerShell窗口中运行：

```powershell
cd "d:\课程\2025_2026\私有云\zhihang\tests\api"
python init_test_data.py
```

这将自动：
- ✅ 检查API服务是否正常运行
- ✅ 注册测试账号（test_user, hr_user）
- ✅ 验证账号登录并获取Token

### 步骤2：运行测试

#### 方式A：运行所有测试
```powershell
pytest -v --html=reports/test_report.html --self-contained-html
```

#### 方式B：只运行特定模块测试
```powershell
# 只运行认证测试
pytest -v test_auth.py

# 只运行简历测试
pytest -v test_resume.py

# 只运行岗位测试
pytest -v test_job.py
```

#### 方式C：使用便捷脚本
```powershell
# 运行所有测试
python run_tests.py

# 运行特定模块
python run_tests.py auth
python run_tests.py resume
python run_tests.py job
```

### 步骤3：查看测试报告

测试完成后，HTML报告会生成在：
```
tests/api/reports/test_report.html
```

用浏览器打开即可查看详细的测试结果。

---

## 📊 测试用例清单

### 🔐 用户认证模块（test_auth.py）- 13个用例

| 用例编号 | 测试场景 | 预期结果 |
|---------|---------|---------|
| TC-REG-001 | 正常注册新用户 | 返回200，注册成功 |
| TC-REG-002 | 重复用户名注册 | 返回400，提示用户名已存在 |
| TC-REG-003 | 弱密码注册 | 返回400，提示密码强度不足 |
| TC-REG-004 | 缺少必填字段 | 返回422，提示字段缺失 |
| TC-LOGIN-001 | 正确账号密码登录 | 返回200，包含Token |
| TC-LOGIN-002 | 密码错误登录 | 返回401，提示密码错误 |
| TC-LOGIN-003 | 不存在的用户登录 | 返回404，提示用户不存在 |
| TC-LOGIN-004 | 登录响应包含Token | Token字段存在且非空 |
| TC-TOKEN-001 | 有效Token访问受保护接口 | 返回200，访问成功 |
| TC-TOKEN-002 | 无Token访问受保护接口 | 返回401，拒绝访问 |
| TC-TOKEN-003 | 无效Token访问受保护接口 | 返回401，Token无效 |
| TC-PERM-001 | 求职者访问HR接口 | 返回403，权限不足 |
| TC-PERM-002 | HR访问Admin接口 | 返回403，权限不足 |

### 📄 简历管理模块（test_resume.py）- 10个用例

| 用例编号 | 测试场景 | 预期结果 |
|---------|---------|---------|
| TC-RES-UPLOAD-001 | 上传有效PDF简历 | 返回200，上传成功 |
| TC-RES-UPLOAD-002 | 上传超大文件(>10MB) | 返回413，文件过大 |
| TC-RES-UPLOAD-003 | 上传非PDF格式 | 返回400，格式不支持 |
| TC-RES-UPLOAD-004 | 未登录上传简历 | 返回401，需要登录 |
| TC-RES-PARSE-001 | 解析标准PDF简历 | 返回200，解析成功 |
| TC-RES-PARSE-002 | 解析损坏的PDF | 返回400，解析失败 |
| TC-RES-LIST-001 | 查询我的简历列表 | 返回200，包含简历数据 |
| TC-RES-DELETE-001 | 删除自己的简历 | 返回200，删除成功 |
| TC-RES-UPDATE-001 | 更新简历信息 | 返回200，更新成功 |
| TC-RES-DOWNLOAD-001 | 下载已上传的简历 | 返回200，文件可下载 |

### 💼 岗位管理模块（test_job.py）- 12个用例

| 用例编号 | 测试场景 | 预期结果 |
|---------|---------|---------|
| TC-JOB-SEARCH-001 | 关键词搜索岗位 | 返回200，包含匹配岗位 |
| TC-JOB-SEARCH-002 | 多条件筛选岗位 | 返回200，符合筛选条件 |
| TC-JOB-SEARCH-003 | 搜索结果分页 | 返回200，包含分页信息 |
| TC-JOB-DETAIL-001 | 查看岗位详情 | 返回200，包含完整信息 |
| TC-JOB-DETAIL-002 | 查看不存在的岗位 | 返回404，岗位不存在 |
| TC-JOB-APPLY-001 | 投递简历到岗位 | 返回200，投递成功 |
| TC-JOB-APPLY-002 | 重复投递同一岗位 | 返回400，已投递过 |
| TC-JOB-APPLY-003 | 未登录投递简历 | 返回401，需要登录 |
| TC-JOB-FAVORITE-001 | 收藏岗位 | 返回200，收藏成功 |
| TC-JOB-FAVORITE-002 | 取消收藏岗位 | 返回200，取消成功 |
| TC-JOB-LIST-001 | 查看我的投递记录 | 返回200，包含投递列表 |
| TC-JOB-STATUS-001 | 查看投递状态 | 返回200，状态正确 |

---

## 🔧 常见问题

### Q1: 测试全部失败，显示 ConnectionError？
**原因：** API服务未启动  
**解决：** 运行 `.\scripts\start_api_gateway.bat` 启动服务

### Q2: 测试显示 401 Unauthorized？
**原因：** 测试账号不存在或密码错误  
**解决：** 运行 `python init_test_data.py` 初始化测试数据

### Q3: 测试显示 404 Not Found？
**原因：** API路径不正确或服务未完全启动  
**解决：** 
1. 检查API服务是否正常（访问 http://127.0.0.1:8080/docs）
2. 检查 conftest.py 中的 API_BASE_URL 配置

### Q4: 如何修改测试账号配置？
编辑 `conftest.py` 文件中的 `TEST_ACCOUNTS` 字典：
```python
TEST_ACCOUNTS = {
    "jobseeker": {
        "username": "your_username",
        "password": "your_password",
    },
    # ...
}
```

### Q5: 如何查看详细日志？
添加 `-s` 参数运行pytest：
```powershell
pytest -v -s test_auth.py
```

---

## 📝 下一步

测试执行完成后，你需要：

1. **记录Bug缺陷**
   - 根据测试报告中的Failed用例
   - 填写《Bug缺陷记录表》

2. **编写测试结论报告**
   - 统计通过率
   - 分析主要问题
   - 给出质量评估

3. **完善测试用例集**
   - 补充实际执行结果
   - 添加截图和日志

---

## 📞 技术支持

如遇到问题，请检查：
1. API服务是否正常运行（访问 http://127.0.0.1:8080/health）
2. Python版本是否为3.11+
3. 依赖是否正确安装（`pip list` 检查）
4. 网络连接是否正常（localhost访问）
