# 职航系统 - UI自动化与压力测试指南

**版本：** V1.0  
**更新日期：** 2026年6月21日  
**作者：** [你的姓名]  

---

## 📋 目录

1. [概述](#概述)
2. [UI自动化测试](#ui自动化测试)
3. [压力测试](#压力测试)
4. [快速开始](#快速开始)
5. [测试结果分析](#测试结果分析)

---

## 概述

本指南介绍如何使用Selenium进行UI自动化测试，以及如何使用Locust进行压力测试。这两个测试补充了接口自动化测试的不足，提供了更全面的测试覆盖。

### 测试工具栈

| 工具 | 用途 | 版本 |
|------|------|------|
| **Selenium** | UI自动化测试 | 4.15.2 |
| **webdriver-manager** | 自动管理浏览器驱动 | 4.0.1 |
| **Locust** | 压力/负载测试 | 2.20.1 |
| **websockets** | WebSocket测试 | 12.0 |

---

## UI自动化测试

### 测试范围

✅ **求职者端（web-jobseeker）**
- 登录页面加载
- 注册页面加载
- 首页加载
- 简历管理页面
- 岗位搜索页面

✅ **HR端（web-hr）**
- HR登录页面
- 数据看板页面
- 岗位管理页面

✅ **AI面试官系统（zhihang-agent-interview）**
- 面试房间页面
- 3D渲染性能测试

✅ **Admin端（zhihang-admin）**
- Admin登录页面
- 用户管理页面
- 内容审核页面

### 执行UI测试

#### 方法1：使用启动脚本（推荐）

```powershell
# 进入项目根目录
cd d:\课程\2025_2026\私有云\zhihang

# 运行UI测试脚本
.\tests\ui\run_ui_test.ps1
```

脚本会提示你选择测试范围：
- 1. 求职者端UI测试
- 2. HR端UI测试
- 3. AI面试官UI测试
- 4. Admin端UI测试
- 5. 全部UI测试

#### 方法2：直接运行pytest

```powershell
# 运行所有UI测试
cd tests/ui
pytest test_ui_automation.py -v --html=reports/test_report_ui.html

# 运行特定模块
pytest test_ui_automation.py::TestJobSeekerUI -v
```

### 注意事项

⚠️ **重要提示：**
1. 确保前端服务已启动（端口3000、3001等）
2. 测试过程中会打开Chrome浏览器窗口
3. 首次运行会自动下载ChromeDriver
4. 如需无头模式（不显示浏览器），修改 `test_ui_automation.py` 中的配置

---

## 压力测试

### 测试场景

🎯 **5种预设测试场景：**

1. **轻度负载测试** - 50用户，10并发，持续60秒
   - 适用：日常功能验证
   
2. **中度负载测试** - 200用户，50并发，持续120秒
   - 适用：常规性能基准
   
3. **重度负载测试** - 500用户，100并发，持续180秒
   - 适用：高并发场景模拟
   
4. **极限压力测试** - 1000用户，200并发，持续300秒
   - 适用：系统极限测试
   
5. **API限流测试** - 100用户，50并发，快速请求
   - 适用：验证限流机制

### 用户行为模拟

👤 **求职者端用户（JobSeekerUser）**
- 搜索岗位（权重3）
- 查看简历列表（权重2）
- 获取学习推荐（权重1）

👔 **HR端用户（HRUser）**
- 查看岗位列表（权重3）
- 查看候选人列表（权重2）
- 查看数据看板（权重1）

🔐 **认证用户（AuthUser）**
- 正常登录（权重5）
- 错误密码登录（权重2）
- 无Token访问（权重1）

⚡ **压力测试用户（APIGatewayStressTest）**
- 快速API请求（触发限流）

### 执行压力测试

#### 方法1：使用启动脚本（推荐）

```powershell
# 进入项目根目录
cd d:\课程\2025_2026\私有云\zhihang

# 运行压力测试脚本
.\tests\performance\run_load_test.ps1
```

脚本会引导你：
1. 选择测试场景（1-6）
2. 确认测试配置
3. 自动执行测试
4. 生成CSV结果文件

#### 方法2：直接使用Locust命令

```powershell
# 轻度负载测试
locust -f tests/performance/locustfile.py \
  --host http://127.0.0.1:8080 \
  --users 50 \
  --spawn-rate 10 \
  --run-time 60s \
  --headless \
  --csv reports/load_test_results

# 带Web界面的测试（可实时监控）
locust -f tests/performance/locustfile.py \
  --host http://127.0.0.1:8080 \
  --users 200 \
  --spawn-rate 50
```

使用Web界面时，访问 http://localhost:8089 查看实时数据。

### 测试结果文件

测试完成后会生成以下文件：

```
reports/
├── load_test_results_stats.csv       # 统计数据
├── load_test_results_failures.csv    # 失败记录
└── load_test_results_history.csv     # 历史数据
```

可以使用Excel打开这些CSV文件进行分析。

---

## 快速开始

### 前置条件

1. ✅ Python 3.11+ 已安装
2. ✅ Chrome浏览器已安装
3. ✅ 职航系统服务已启动

### 一键执行所有测试

```powershell
# 1. 安装依赖
cd d:\课程\2025_2026\私有云\zhihang\tests\api
pip install -r requirements.txt

# 2. 运行接口自动化测试
cd ..
pytest api/test_auth.py api/test_jobseeker.py api/test_hr.py api/test_admin_ai_api.py -v --html=api/reports/test_report_complete.html

# 3. 运行UI自动化测试（可选，需要前端服务启动）
cd ui
.\run_ui_test.ps1

# 4. 运行压力测试（可选，需要后端服务启动）
cd ..\performance
.\run_load_test.ps1
```

---

## 测试结果分析

### UI自动化测试结果

**查看报告：**
```
tests/ui/reports/test_report_ui.html
```

**关键指标：**
- ✅ 页面加载成功数
- ⚠️ 页面加载失败数
- 📊 3D渲染加载时间
- 🎨 浏览器兼容性

### 压力测试结果

**查看报告：**
```
reports/load_test_results_stats.csv
```

**关键指标：**

| 指标 | 说明 | 健康值 |
|------|------|--------|
| **RPS** | 每秒请求数 | >100 |
| **平均响应时间** | 所有请求的平均响应时间 | <500ms |
| **中位数响应时间** | 50%请求的响应时间 | <300ms |
| **95%响应时间** | 95%请求的响应时间 | <1000ms |
| **失败率** | 失败请求占比 | <1% |
| **最大响应时间** | 最慢请求的响应时间 | <5000ms |

**性能等级评估：**

| 等级 | RPS | 平均响应时间 | 失败率 | 评价 |
|------|-----|------------|--------|------|
| ⭐⭐⭐⭐⭐ | >500 | <200ms | <0.1% | 优秀 |
| ⭐⭐⭐⭐☆ | 200-500 | 200-500ms | <1% | 良好 |
| ⭐⭐⭐☆☆ | 100-200 | 500-1000ms | <5% | 中等 |
| ⭐⭐☆☆☆ | 50-100 | 1000-2000ms | <10% | 较差 |
| ⭐☆☆☆☆ | <50 | >2000ms | >10% | 差 |

### 常见问题

**Q1: UI测试时浏览器无法打开？**
- A: 检查Chrome是否安装，或尝试手动下载ChromeDriver

**Q2: 压力测试连接被拒绝？**
- A: 确保API网关服务已启动（端口8080）

**Q3: 测试结果不理想？**
- A: 检查服务器资源（CPU、内存）、数据库连接池配置、网络带宽

**Q4: 如何增加测试用户数？**
- A: 修改启动脚本中的 `$users` 参数，或直接使用Locust命令

---

## 附录

### A. 依赖安装

```powershell
# 安装所有测试依赖
pip install selenium==4.15.2 webdriver-manager==4.0.1 locust==2.20.1 websockets==12.0
```

### B. 文件结构

```
tests/
├── api/                          # 接口自动化测试
│   ├── test_auth.py
│   ├── test_jobseeker.py
│   ├── test_hr.py
│   ├── test_admin_ai_api.py
│   ├── utils.py
│   ├── conftest.py
│   ├── requirements.txt
│   └── reports/                  # 接口测试报告
│       └── test_report_complete.html
│
├── ui/                           # UI自动化测试
│   ├── test_ui_automation.py
│   ├── run_ui_test.ps1
│   └── reports/                  # UI测试报告
│       └── test_report_ui.html
│
└── performance/                  # 压力测试
    ├── locustfile.py
    ├── run_load_test.ps1
    └── reports/                  # 压力测试结果
        ├── load_test_results_stats.csv
        └── load_test_results_failures.csv
```

### C. 参考文档

- Selenium官方文档: https://www.selenium.dev/documentation/
- Locust官方文档: https://docs.locust.io/
- pytest官方文档: https://docs.pytest.org/

---

**最后更新：** 2026-06-21  
**维护者：** [你的姓名]
