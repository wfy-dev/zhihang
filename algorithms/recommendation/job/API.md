# 岗位推荐引擎 API 接口说明

> 负责人：lqz  
> Issue: [IJR9CB](https://gitee.com/ccskc/zhihang/issues/IJR9CB) (引擎开发) / [IJRAQ4](https://gitee.com/ccskc/zhihang/issues/IJRAQ4) (网关集成)  
> 状态：✅ 已完成，已通过 Postman 联调

---

## 概述

岗位推荐引擎实现完整推荐链路：**多路召回 → LightGBM 粗排 → DeepFM 精排 → MMR 重排 → 匹配解释**。

三个接口通过 API 网关（`:8080`）暴露给前端，无需单独启动引擎服务。

| 接口 | 方法 | 路径 | 场景 |
|------|:--:|------|------|
| 首页智能推荐 | POST | `/api/jobs/recommend` | 首页"为你推荐" |
| 单岗位匹配分析 | POST | `/api/jobs/{job_id}/match` | 岗位详情页 / 投递前评估 |
| 相似岗位推荐 | POST | `/api/jobs/{job_id}/similar` | 岗位详情页"看了又看" |

所有接口需要登录认证，请求头携带 `Authorization: Bearer <token>`。

---

## 1. 首页智能推荐

**POST /api/jobs/recommend**

用户画像匹配全量岗位，经过 5 个阶段输出 TOP N 推荐结果。

### 请求

```json
{
  "user_skills": ["Python", "Java", "Spring Boot", "MySQL"],
  "user_education": "本科",
  "user_city": "北京",
  "user_salary_expect": 20,
  "top_n": 20
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|:--:|------|
| user_skills | string[] | 否 | 用户技能标签，为空则从数据库画像读取 |
| user_education | string | 否 | 用户学历（博士/硕士/本科/大专/高中） |
| user_city | string | 否 | 期望城市 |
| user_salary_expect | int | 否 | 期望薪资（K），如 20 表示 20K |
| top_n | int | 否 | 返回数量，默认 20，1-50 |

### 响应

```json
{
  "candidates": [
    {
      "id": "1",
      "title": "Java后端开发",
      "company": "京东",
      "city": "北京",
      "salary_min": 24,
      "salary_max": 31,
      "required_skills": ["Java", "Spring Boot", "MySQL", "Redis"],
      "required_education": "本科",
      "match_score": 97,
      "match_summary": "🏆 强烈推荐！薪资可进一步了解",
      "match_skill_score": 100.0,
      "match_edu_score": 100.0,
      "match_city_score": 100.0,
      "match_salary_score": 86.7,
      "match_skills": ["Java", "Spring Boot", "MySQL", "Redis"],
      "match_missing": [],
      "match_highlights": [
        "技能高度匹配 (100%)，已掌握 4/4 项核心技能",
        "学历完全符合要求",
        "同城岗位 (北京)"
      ],
      "match_gaps": [],
      "rerank_order": 1
    }
  ],
  "stats": { "content": 45, "collaborative": 0, "hot": 0, "vector": 0 },
  "recall_count": 45,
  "coarse_count": 45,
  "fine_count": 20,
  "rerank_count": 17
}
```

### 匹配度分级

| match_score | 评语前缀 | 含义 |
|:----------:|------|------|
| ≥ 85 | 🏆 强烈推荐 | 各项条件高度匹配 |
| 70-84 | 👍 推荐投递 | 综合条件良好 |
| 55-69 | 👀 可尝试 | 有短板但可作备选 |
| < 55 | 📌 不理想 | 差距较大，建议优先其他 |

---

## 2. 单岗位匹配分析

**POST /api/jobs/{job_id}/match**

针对指定岗位做四维度匹配度计算，用于岗位详情页展示和投递前能力评估。

不跑全链路，只计算匹配度。

### 请求

```json
{
  "user_skills": ["Python", "Java", "Spring Boot", "MySQL"],
  "user_education": "本科",
  "user_city": "北京",
  "user_salary_expect": 20
}
```

### 响应

```json
{
  "job_id": "1",
  "job_title": "Java后端开发",
  "company": "京东",
  "city": "北京",
  "salary_min": 24,
  "salary_max": 31,
  "required_skills": ["Java", "Spring Boot", "MySQL", "Redis"],
  "required_education": "本科",
  "match_score": 97,
  "match_skill_score": 100.0,
  "match_edu_score": 100.0,
  "match_city_score": 100.0,
  "match_salary_score": 86.7,
  "match_summary": "🏆 强烈推荐！薪资可进一步了解",
  "match_skills": ["Java", "Spring Boot", "MySQL", "Redis"],
  "match_missing": [],
  "match_extra": ["Python", "Docker", "Linux"],
  "match_highlights": [
    "技能高度匹配 (100%)，已掌握 4/4 项核心技能",
    "学历完全符合要求",
    "同城岗位 (北京)"
  ],
  "match_gaps": []
}
```

### 匹配维度权重

| 维度 | 权重 | 说明 |
|------|:--:|------|
| 技能匹配 | 40% | 用户技能 ∩ 岗位要求 |
| 学历匹配 | 20% | 学历等级逐级扣 25 分 |
| 城市匹配 | 20% | 同城 100 / 同层级 50 / 其他 30 |
| 薪资匹配 | 20% | 期望在范围内→100 |

---

## 3. 相似岗位推荐

**POST /api/jobs/{job_id}/similar**

基于岗位技能 TF-IDF 向量做余弦相似度检索，返回 Top N 相似岗位。

只跑向量召回单路。

### 请求

```json
{
  "top_n": 5,
  "exclude_job_id": null
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|:--:|------|
| top_n | int | 否 | 返回数量，默认 10，1-20 |
| exclude_job_id | string | 否 | 排除的岗位ID，默认排除自身 |

### 响应

```json
{
  "reference_job": {
    "id": "9",
    "title": "Python后端开发",
    "company": "美菜网"
  },
  "similar_jobs": [
    {
      "id": "39",
      "title": "数据分析师",
      "company": "京东",
      "city": "北京",
      "salary_min": 18,
      "salary_max": 30,
      "required_skills": ["MySQL", "Python", "SQL"],
      "similarity": 0.3673
    }
  ]
}
```

---

## 全链路技术说明

```
全量岗位 (~500)
    ↓
[1.召回] 4路融合 → ~300 候选
    ├── 内容召回 (技能+学历+城市+薪资 4维加权)
    ├── 协同召回 (Jaccard 相似度)
    ├── 热度召回 (浏览/投递加权+时间衰减)
    └── 向量召回 (TF-IDF 余弦相似度)
    ↓
[2.粗排] LightGBM → ~200 候选
    └── 3分类模型(忽略/点击/投递)，7维特征
    └── 模型不存在时回退规则排序
    ↓
[3.精排] DeepFM/DNN → TOP 20
    └── FM一阶 + FM二阶交叉 + DNN
    └── 模型不存在时回退规则排序
    ↓
[4.重排] MMR 多样性打散
    └── 同公司≤2，同类型≤3，3级兜底
    ↓
[5.解释] 匹配度 + 推荐理由
    └── 4维评分 + 4档自然语言评语
    ↓
返回 TOP N
```

## 本地测试

```bash
# 启动网关
cd apps/api-gateway
python -m uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload

# Postman 测试
# 1. 登录
POST http://localhost:8080/api/auth/login
Body: {"account": "admin", "password": "admin123"}

# 2. 带 token 调接口
POST http://localhost:8080/api/jobs/recommend
Headers: Authorization: Bearer <token>
Body: {"user_skills": ["Python","Java"], "user_city": "北京"}
```

## 数据库依赖

| 表 | 用途 |
|------|------|
| `jobs` | 岗位基础信息 |
| `companies` | 公司名称 |
| `job_skills` + `skills` | 岗位要求技能 |
| `applications` | 协同召回交互矩阵 |
| `resume_parsed` + `resumes` | 用户技能/学历 |
| `job_seeker_profiles` | 用户城市/薪资期望 |

数据库连接不可用时，引擎自动回退 Mock 数据，不影响服务可用性。
