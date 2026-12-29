# 公司推荐引擎（company）

## 基本信息
- **负责人**：郭昕灵
- **目标**：基于多维目标评分模型，实现千人千面的公司级推荐与热招岗位透出
- **开发状态**：✅ V3 生产级稳定版已完成，全链路跑通
- **技术栈**：Python + PostgreSQL + FastAPI + python-dotenv

## 文件说明

| 文件 | 说明 |
|------|------|
| `company_engine.py` | **核心引擎**—多目标加权计算模型，实时多表 `LEFT JOIN` 与脏数据防范 |
| `server.py` | **服务层**—FastAPI 路由控制，提供核心推荐接口与探活接口 |
| `.env.example` | **配置模板**—数据库连接凭证与环境变量模板 |
| `README.md` | 模块工程说明文档 |

## 完整链路

```text
接收用户画像 (期望薪资/行业/城市)
    ↓
[1. 实时查询] 直连 PostgreSQL，联合 companies, jobs, company_reviews
    ↓
[2. 动态打分] 薪资匹配(30%) + 行业匹配(20%) + 潜力(20%) + 文化(15%) + 活跃度(15%)
    ↓
[3. 解释生成] 依据极值生成动态自然语言推荐理由
    ↓
    返回 TOP 5 公司列表（含 recommendation_score + recommend_reason + active_jobs）
```

### 实时查询与容错层
- **输入**：`POSTGRES_DSN` 数据库连接凭证
- **输出**：包含全量公司五维基础数据的列表
- **机制**：摒弃静态单例缓存，每次请求实时触发多表关联；内置 `finally` 级数据库连接释放机制，严防高并发下的内存泄漏。

### 多维加权打分
- **薪资匹配度 (30%)**：基于期望薪资与均薪绝对差值的归一化惩罚算法。
- **行业匹配度 (20%)**：精准对口赋满分，跨界给予基础兜底。
- **发展潜力分 (20%)**：企业真实信用评级数据的直接映射。
- **企业文化分 (15%)**：聚合 `company_reviews` 表中真实员工评价均分。
- **活跃度得分 (15%)**：聚合 `jobs` 表中 `active` 状态的在招岗位数量。

### 运行方式

```bash
# 1. 环境准备 (请先执行 001_init_schema.sql 初始化数据库)
# 复制 .env.example 生成 .env 并配置本地 postgres 凭证

# 2. 安装依赖
pip install fastapi uvicorn psycopg2 python-dotenv

# 3. 启动 FastAPI 服务
python server.py

# 浏览器打开 Swagger UI 进行接口联调：
# [http://127.0.0.1:5002/docs](http://127.0.0.1:5002/docs)
```

## 接口调用

### 健康检查
`GET /health`

### 核心推荐接口
`POST /recommend`
```json
{
  "expected_salary": 25000,
  "target_industry": "人工智能",
  "intended_city": "北京"
}
```

响应示例：
```json
{
  "request_id": "uuid-string",
  "generated_at": "2026-06-01T12:00:00Z",
  "items": [
    {
      "company_name": "智谱AI",
      "industry": "人工智能",
      "recommendation_score": 88.5,
      "recommend_reason": "行业完美对口，且薪资符合预期",
      "active_jobs": ["算法工程师", "Python开发", "产品经理"]
    }
  ]
}
```

## 开发进度

| 期次 | 内容 | 状态 |
|------|------|------|
| 第一期 | 基础双维打分模型（薪资+潜力）验证 | ✅ 已完成 |
| 第二期 | 升级五维加权模型与实时多表查询 (`LEFT JOIN`) | ✅ 已完成 |
| 第三期 | FastAPI 接口封装与 Swagger UI 契约对齐 | ✅ 已完成 |
| 第四期 | 修复单例脏缓存与数据库连接泄露隐患 | ✅ 已完成 |

## 验收标准

| 指标 | 要求 | 状态 |
|------|------|------|
| 全链路跑通 | 实时查库→加权计算→解释生成→接口返回 | ✅ |
| 数据实时性 | 拒绝脏数据，每次请求拉取最新公司状态 | ✅ |
| 工程健壮性 | 具备异常捕获与数据库连接自动释放机制 | ✅ |
| 接口规范 | 成功对齐 API Gateway 探活要求 (`/health`) | ✅ |
| 推荐理由 | 每家公司依据分值附带动态自然语言评语 | ✅ |