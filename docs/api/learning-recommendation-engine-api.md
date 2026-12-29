# 学习内容推荐引擎接口

推荐引擎只接收 `user_id`、`target_job_id`、学习时间等标识参数，不接收前端传入的能力分数、岗位分数或资源列表。后端会从真实数据库读取：

- 用户当前五维能力：`ability_radar` 最新快照
- 用户技能掌握：`user_skill_masteries`，缺省时补充 `resume_parsed.skills` / `resumes.parsed_data.skills`
- 目标岗位要求：`job_ability_requirements` + `jobs` + `job_skills` + `skills`
- 学习资源库：`learning_resources` + `interview_experiences` + `question_bank`

## 请求体

```json
{
  "user_id": 6,
  "target_job_id": 1,
  "available_hours_per_week": 8,
  "target_weeks": 4,
  "persist": false
}
```

## 差距分析

```http
POST /api/learning-recommendations/gap-analysis
```

输出用户当前五维能力、岗位期望五维能力之间的差距，并识别缺失技能。

## 推荐资源

```http
POST /api/learning-recommendations/recommended-resources?limit=12
```

输出按优先级排序的资源卡片。排序策略为：技能命中度、能力差距、资源类型匹配、耗时效率、难度适配。

## 学习路径

```http
POST /api/learning-recommendations/learning-path
```

输出按周拆解的学习计划，包括每周主题、任务、里程碑和复盘任务。

## 预期提升

```http
POST /api/learning-recommendations/expected-improvement
```

输出完成学习计划后岗位匹配度的预期提升说明。

## 时间预估

```http
POST /api/learning-recommendations/time-estimate
```

输出总学习时长和每周预计任务时长。

## 综合接口

```http
POST /api/learning-recommendations
```

一次性返回差距分析、推荐资源、学习路径、预期提升、时间预估。`persist=true` 时会保存到 `study_plans` 和 `study_plan_tasks`。
