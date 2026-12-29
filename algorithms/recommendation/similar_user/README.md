# 相似用户推荐引擎

> **更新日期：2026年5月26日**

## 用途

根据用户能力画像，计算用户间的余弦相似度，筛选 Top-K 相似用户，并聚合相似用户群的行为，生成协同推荐的岗位和面经列表。提供 RESTful API 服务。

---

## 目录结构

```
similar-user/
├── README.md                      # 本文件
├── requirements.txt               # 依赖文件
├── .env                           # 环境变量配置（不提交到仓库）
├── code/
│   ├── mock_data.py               # 模拟数据（后续替换为数据库查询）
│   ├── user_similarity.py         # 特征向量构建 + 余弦相似度 + Top-K 筛选
│   ├── collaborative_recommend.py # 协同推荐聚合
│   └── main.py                    # 本地验证入口
└── api/                           # FastAPI 后端服务
    ├── __init__.py                # 包标识
    ├── main.py                    # FastAPI 应用入口
    ├── database.py                # PostgreSQL 数据库连接配置
    ├── models.py                  # 数据模型定义
    ├── crud.py                    # 数据库查询函数
    ├── schemas.py                 # Pydantic 请求/响应模型
    ├── router.py                  # API 路由定义
    └── service.py                 # 算法服务层（集成相似度计算与协同推荐）
```

---

## 运行方式

### 本地验证（第一周）

```bash
cd code
python main.py
```

### API 服务启动（第二周）

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量（复制 .env 并填入真实数据库密码）
cp .env .env.local
# 编辑 .env.local，将 change_me 替换为实际密码

# 3. 启动服务
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# 4. 访问 Swagger 文档
# http://localhost:8000/docs
```

---

## API 接口总览

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 健康检查 |
| GET | `/health` | 服务状态 |
| POST | `/api/v1/recommend/similar-users` | 获取当前用户的相似用户列表 |
| POST | `/api/v1/recommend/similar-users/jobs` | 获取协同推荐的岗位列表 |
| POST | `/api/v1/recommend/similar-users/interviews` | 获取协同推荐的面经列表 |

---

## 依赖

- Python 3.10+
- FastAPI / Uvicorn
- PostgreSQL 15+ (psycopg2-binary)
- python-dotenv
- Pydantic v2

---

## 输入

- 用户画像数据（专业技能、项目经验、沟通表达、学习能力、抗压能力、技能标签、学历）
- 用户行为日志（投递、收藏）

---

## 输出

- Top-K 相似用户列表（含相似度分数）
- 协同推荐岗位列表
- 协同推荐面经列表

---

## 负责人

- fky

---

## 注意事项

- `.env` 文件需要包含数据库密码，记得修改它
- 第一周使用 `mock_data.py` 模拟数据，第二周已切换为 PostgreSQL 数据库真实查询
- 由于是课程作业，算法从数据库中获取全部用户数据来计算 Top-K
- api文件夹中的文件用于在单独端口上创建接口以测试功能，不影响主端口
- 我于第二周将文件夹名字从similar-user修改成similar_user，以解决引入问题(-会被当成减号)