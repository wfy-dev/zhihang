# 学习内容推荐接口

负责人：fy

## 模块位置

```text
algorithms/recommendation/learning/
apps/api-gateway/app/learning_repository.py
apps/api-gateway/app/main.py
```

## 数据来源

学习推荐接口已对接 PostgreSQL，不再要求前端提交完整 mock 数据。

- 用户能力：`ability_radar`
- 用户技能：`resumes.parsed_data` / `resume_parsed.skills`
- 岗位信息：`jobs`
- 岗位技能要求：`job_skills`、`skills`
- 学习资源：`learning_resources.tags`
- 学习计划保存：`study_plans`、`study_plan_tasks`

如果本地初始化后缺少样例数据，执行：

```powershell
psql -h 127.0.0.1 -p 5432 -U zhihang -d zhihang -f scripts/db/postgresql/002_seed_learning_recommendation.sql
psql -h 127.0.0.1 -p 5432 -U zhihang -d zhihang -f scripts/db/postgresql/003_enhance_learning_knowledge_base.sql
```

## 算法策略

当前推荐不是简单按标签过滤，而是多因子综合排序：

| 因子 | 权重 | 说明 |
| --- | ---: | --- |
| `skill_coverage` | 0.42 | 是否命中缺失技能和岗位关键技能 |
| `ability_gap` | 0.24 | 是否覆盖最大能力差距维度 |
| `resource_type` | 0.14 | 资源类型是否适合该短板，例如项目经验优先实战项目 |
| `time_efficiency` | 0.12 | 在相同收益下优先推荐耗时更短的资源 |
| `difficulty_fit` | 0.08 | 根据用户当前准备度匹配基础/进阶/高级资源 |

响应中会返回 `score_detail`、`reason`、`fit_level` 和 `recommendation_meta.confidence_score`，用于解释推荐结果。

## 查询可推荐用户

```text
GET /api/learning-recommendations/users
```

响应示例：

```json
[
  {
    "id": 7,
    "username": "student001",
    "email": "student001@example.com",
    "target_position": "后端开发工程师"
  }
]
```

## 查询可推荐岗位

```text
GET /api/learning-recommendations/jobs
```

响应示例：

```json
[
  {
    "id": 1,
    "title": "后端开发工程师",
    "company": "星河科技",
    "category": "后端开发",
    "description": "负责业务接口、数据库建模和服务端性能优化"
  }
]
```

## 查询学习资源知识库

```text
GET /api/learning-recommendations/knowledge-base
```

可选查询参数：

| 参数 | 说明 | 示例 |
| --- | --- | --- |
| `skill` | 按技能或资源标签过滤 | `Redis` |
| `resource_type` | 按资源类型过滤 | `project` |
| `difficulty` | 按难度过滤 | `basic` |

示例：

```text
GET /api/learning-recommendations/knowledge-base?skill=Redis
```

响应示例：

```json
[
  {
    "id": 1,
    "title": "Redis 入门与实战",
    "type": "course",
    "url": "https://example.com/resources/redis-basic",
    "knowledge_tags": ["redis", "professional_skill", "backend"],
    "target_ability": "professional_skill",
    "estimated_hours": 5.0,
    "difficulty": "basic",
    "skills": [
      {
        "id": 7,
        "name": "Redis",
        "category": "backend",
        "weight": 1
      }
    ]
  }
]
```

## 生成学习推荐

```text
POST /api/learning-recommendations
```

请求体：

```json
{
  "user_id": 7,
  "target_job_id": 1,
  "available_hours_per_week": 8,
  "target_weeks": 4,
  "persist": false
}
```

字段说明：

- `user_id`：求职者用户 ID。
- `target_job_id`：目标岗位 ID。
- `available_hours_per_week`：每周可投入学习小时数；不传时默认 8。
- `target_weeks`：学习周期；不传时默认 4。
- `persist`：是否保存生成的学习计划。为 `true` 时写入 `study_plans` 和 `study_plan_tasks`。

响应示例：

```json
{
  "user_id": 7,
  "target_job_id": 1,
  "gap_analysis": {
    "top_gap_dimension": "project_experience",
    "top_gap_dimension_name": "项目经验",
    "missing_skills": [
      {
        "id": 7,
        "name": "Redis",
        "importance": 5
      }
    ],
    "dimension_gaps": [
      {
        "dimension": "project_experience",
        "dimension_name": "项目经验",
        "current": 50,
        "expected": 81,
        "gap": 31
      }
    ]
  },
  "recommended_resources": [
    {
      "resource_id": 1,
      "title": "Redis 入门与实战",
      "type": "course",
      "url": "https://example.com/resources/redis-basic",
      "target_ability": "professional_skill",
      "target_ability_name": "专业技能",
      "estimated_hours": 5.0,
      "difficulty": "basic",
      "priority_score": 0.8971,
      "reason": "命中缺失技能 Redis，且补齐专业技能短板，且预计耗时较短",
      "fit_level": "strong",
      "score_detail": {
        "skill_coverage": 1.0,
        "ability_gap": 0.7429,
        "resource_type": 1.0,
        "time_efficiency": 1.0,
        "difficulty_fit": 0.75
      },
      "learning_objective": "围绕专业技能提升，重点掌握Redis",
      "knowledge_tags": ["redis", "professional_skill", "backend"],
      "matched_skills": ["Redis"]
    }
  ],
  "weekly_plan": [
    {
      "week": 1,
      "theme": "第 1 周：聚焦专业技能提升",
      "focus_dimension": "professional_skill",
      "focus_dimension_name": "专业技能",
      "tasks": [
        {
          "resource_id": 1,
          "title": "Redis 入门与实战",
          "task_content": "完成《Redis 入门与实战》",
          "estimated_hours": 5.0,
          "target_ability": "professional_skill",
          "target_ability_name": "专业技能"
        }
      ],
      "milestone": "能结合目标岗位要求说明本周学习内容，并产出可展示的练习或项目记录",
      "review_task": "复盘本周产出，记录掌握技能、项目证据和仍需补齐的问题",
      "estimated_hours": 5.0
    }
  ],
  "expected_improvement": "完成 4 周学习后，岗位匹配度预计提升 8%-15%",
  "estimated_total_hours": 24.0,
  "knowledge_base_summary": {
    "resource_count": 40,
    "resource_type_distribution": {
      "course": 16,
      "project": 9
    },
    "covered_missing_skill_count": 3
  },
  "recommendation_meta": {
    "strategy": "skill_gap + ability_gap + resource_type + time_efficiency + difficulty_fit",
    "confidence_score": 1.0
  }
}
```

当 `persist=true` 时，响应会额外返回：

```json
{
  "plan_id": 1
}
```
