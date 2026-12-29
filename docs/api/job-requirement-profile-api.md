# 岗位要求画像接口

## 获取目标岗位要求画像

- Method: `GET`
- Path: `/api/jobs/{job_id}/requirements-profile`
- Auth: 暂不要求登录

### 返回字段

```json
{
  "job_id": 1,
  "title": "大数据开发工程师",
  "company_name": "智联数据",
  "category": "数据开发",
  "description": "负责离线数据开发、数仓建模和 Spark 任务优化",
  "requirements": "Java SQL Spark Linux",
  "ability_expectations": {
    "professional_skill": 86,
    "project_experience": 82,
    "communication": 72,
    "learning_ability": 78,
    "pressure_resilience": 80
  },
  "required_skills": [
    {
      "skill_id": 22,
      "skill_name": "Spark",
      "category": "data",
      "is_must": true,
      "importance": 5
    }
  ],
  "skill_tree": [
    {
      "category": "data",
      "skills": [
        {
          "skill_id": 22,
          "skill_name": "Spark",
          "category": "data",
          "is_must": true,
          "importance": 5
        }
      ]
    }
  ],
  "source": "manual",
  "confidence": 1.0
}
```

### 数据来源

接口优先读取 `job_ability_requirements` 表中按 `job_id` 配置的五维期望值。没有配置时，会根据 `jobs`、`job_skills`、`skills` 的岗位文本与技能要求推断五维分数，并以 `source='rule'` 写回 `job_ability_requirements`。

技能树来自 `job_skills` 关联 `skills`，按技能分类聚合；`is_must=true` 的技能 `importance=5`，否则 `importance=3`。
