# 面经推荐引擎接口（v1）
## 1. 目标
根据用户目标岗位、短板维度和技能标签，返回可解释的面经推荐结果。

## 2. 服务地址
- 本地默认：`http://127.0.0.1:5001`

## 3. 接口列表
### 3.1 健康检查
- 方法：`GET`
- 路径：`/health`
- 返回示例：
```json
{
  "status": "ok",
  "module": "interview-exp-recommendation"
}
```

### 3.2 面经推荐
- 方法：`POST`
- 路径：`/recommend`
- 请求契约：`shared/contracts/interview-exp-recommend-request.v1.schema.json`
- 响应契约：`shared/contracts/interview-exp-recommend-response.v1.schema.json`

请求示例：
```json
{
  "user_id": "u001",
  "target_job_title": "后端开发工程师",
  "target_job_tags": ["后端", "服务端", "高并发"],
  "weakness_dimensions": ["project_experience", "communication"],
  "dimension_gap_scores": {
    "project_experience": 20,
    "communication": 12
  },
  "user_skills": ["python", "redis", "sql"],
  "exclude_exp_ids": ["exp_backend_004"],
  "top_n": 5
}
```

响应示例：
```json
{
  "request_id": "44d59dbe-3f5f-4f03-90f4-6e991e08c2b4",
  "generated_at": "2026-05-22T09:40:01+00:00",
  "items": [
    {
      "exp_id": "exp_backend_001",
      "title": "字节后端一面：缓存击穿与一致性高频追问",
      "company": "字节跳动",
      "job_role": "后端开发工程师",
      "publish_time": "2026-05-19T09:30:00+00:00",
      "score": 0.8842,
      "tags": ["后端", "python", "redis", "缓存", "高并发"],
      "matched_weakness_dimensions": ["project_experience"],
      "reason": "目标岗位标签匹配度高；覆盖短板维度：project_experience；命中技能标签：python, redis；社区反馈质量较高；发布时间较新",
      "ai_summary": "重点围绕 Redis 缓存一致性、击穿保护和数据库回源策略展开。",
      "high_frequency_questions": [
        "如何设计缓存与数据库双写一致性方案？",
        "缓存雪崩和击穿的区别是什么？"
      ]
    }
  ],
  "stats": {
    "candidate_count": 8,
    "returned_count": 5,
    "requested_top_n": 5,
    "used_fallback": 0,
    "exclude_count": 1,
    "average_score": 0.7315
  }
}
```
