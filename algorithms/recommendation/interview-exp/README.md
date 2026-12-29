# 面经推荐引擎（interview-exp）
- 负责人：陈虹汛
- 目标：根据目标岗位与短板推荐高相关面经
- 输入：目标岗位、能力短板、面经标签
- 输出：面经推荐列表、AI摘要、高频题目提示

## 开发状态
- ✅ v1 最小可运行版本已完成（mock 数据 + 召回排序 + FastAPI）
- ✅ 支持按目标岗位、短板维度、技能标签进行推荐
- ✅ 支持排除已读面经、TopN 控制与推荐理由输出

## 目录结构
- `mock_data.py`：面经 mock 数据
- `pipeline.py`：推荐主流程（打分、排序、兜底）
- `server.py`：FastAPI 服务入口
- `tests/test_pipeline.py`：核心推荐逻辑单测
- `requirements.txt`：模块依赖

## 本地运行
```bash
python3 -m pip install -r requirements.txt
python3 server.py
```

默认端口：`5001`  
文档地址：`http://127.0.0.1:5001/docs`

## 快速测试
```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

## 接口
### 健康检查
- `GET /health`

### 推荐接口
- `POST /recommend`

请求示例：
```json
{
  "user_id": "u001",
  "target_job_title": "后端开发工程师",
  "target_job_tags": ["后端", "服务端", "高并发"],
  "weakness_dimensions": ["project_experience", "communication"],
  "dimension_gap_scores": {
    "project_experience": 24,
    "communication": 12
  },
  "user_skills": ["python", "redis", "sql"],
  "exclude_exp_ids": ["exp_backend_004"],
  "top_n": 5
}
```

## 契约对齐
- 请求契约：`shared/contracts/interview-exp-recommend-request.v1.schema.json`
- 响应契约：`shared/contracts/interview-exp-recommend-response.v1.schema.json`

## 后续扩展
- 接入真实面经库与行为日志（替换 mock 数据）。
- 引入用户反馈回流（点击/收藏）进行在线调权。
- 与编排器联动，将短板维度由诊断智能体实时透传。
