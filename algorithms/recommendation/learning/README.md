# 学习内容推荐引擎

负责人：fy

## 模块定位

本模块属于推荐系统中的学习内容推荐引擎，用于根据用户能力与目标岗位要求的差距，推荐学习资源并生成可执行的学习路径。

## 核心流程

1. 差距分析：对比用户五维能力分数与目标岗位要求，识别最大短板和缺失技能。
2. 资源匹配：根据短板维度和缺失技能匹配课程、练习题、面经、实战项目。
3. 优先级排序：按照“影响最大、耗时最短”的原则生成排序分数。
4. 路径规划：按周拆解任务，输出里程碑和预期提升。

## 输入

- 用户当前能力：从 PostgreSQL `ability_radar` 查询。
- 用户技能：从 `resume_parsed.skills` 或 `resumes.parsed_data` 查询。
- 目标岗位要求：从 `jobs`、`job_skills`、`skills` 查询。
- 学习资源库：从 `learning_resources` 查询，并用 `tags` 匹配技能和能力维度。
- 学习约束：接口传入每周可投入时间和目标学习周期。

## 输出

- 能力差距分析。
- 推荐资源列表。
- 周学习路径。
- 预期提升和时间估算。

## 后端接口

接口已挂载到 API Gateway：

```text
GET  /api/learning-recommendations/users
GET  /api/learning-recommendations/jobs
POST /api/learning-recommendations
```

接口文档见：

```text
docs/api/learning-recommendation-api.md
```

## 当前实现

1. `analyze_gap`
2. `rank_resources`
3. `build_weekly_plan`
4. `build_learning_recommendation`

## 增强点

- 多因子排序：技能覆盖、能力差距、资源类型适配、耗时效率、难度适配。
- 可解释推荐：每个资源返回 `reason`、`fit_level`、`score_detail`、`learning_objective`。
- 知识库摘要：推荐结果返回资源总数、类型分布、缺失技能覆盖情况和置信度。
- 路径规划：按周生成聚焦维度、任务、里程碑和复盘任务。
- 数据库闭环：推荐结果可保存到 `study_plans` 和 `study_plan_tasks`。

## 知识库接口

学习资源库由 `learning_resources` 表承载，资源的 `tags` 用于描述技能、能力维度和场景标签。

```text
GET /api/learning-recommendations/knowledge-base
GET /api/learning-recommendations/knowledge-base?skill=Redis
GET /api/learning-recommendations/knowledge-base?resource_type=project
```

扩展知识库样例数据：

```powershell
psql -h 127.0.0.1 -p 5432 -U zhihang -d zhihang -f scripts/db/postgresql/003_enhance_learning_knowledge_base.sql
```
