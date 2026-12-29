# 学习资源库接口

## 获取平台学习资源库

- Method: `GET`
- Path: `/api/learning-recommendations/resource-library`
- Auth: 暂不要求登录

该接口把平台内容库统一整理成学习资源库，包含四类核心资源：

| 业务分类 | `resource_category` | 数据来源 |
| --- | --- | --- |
| 微课视频 | `micro_course_video` | `learning_resources` 中的 `course` / `video` |
| 面经 | `interview_experience` | `interview_experiences` + `experience_tags` |
| 练习题 | `practice_question` | `question_bank` + `question_skills` + `skills` |
| 实战项目 | `hands_on_project` | `learning_resources` 中的 `project` |

### 查询参数

| 参数 | 说明 | 示例 |
| --- | --- | --- |
| `skill` | 按技能名或资源标签过滤 | `Python` |
| `resource_type` | 按资源类型或业务分类过滤 | `micro_course_video` / `interview_experience` / `practice_question` / `hands_on_project` |
| `difficulty` | 按难度过滤 | `basic` / `intermediate` / `advanced` |

### 示例

```http
GET /api/learning-recommendations/resource-library?resource_type=practice_question
```

### 响应字段

```json
[
  {
    "id": 2000001,
    "source_table": "question_bank",
    "source_id": 1,
    "title": "请说明 Redis 缓存穿透的解决方案",
    "type": "exercise",
    "resource_category": "practice_question",
    "url": null,
    "knowledge_tags": ["backend", "exercise", "professional_skill", "Redis"],
    "target_ability": "professional_skill",
    "estimated_hours": 0.5,
    "difficulty": "basic",
    "skills": [
      {
        "id": 7,
        "name": "Redis",
        "category": "backend",
        "weight": 1
      }
    ],
    "summary": "可从布隆过滤器、缓存空值、参数校验等方向回答。",
    "popularity": 12
  }
]
```

原有 `/api/learning-recommendations/knowledge-base` 也会使用同一套聚合逻辑，因此学习推荐算法可以直接消费这些平台内容资源。
