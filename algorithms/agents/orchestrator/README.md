# 智能体编排器（orchestrator）
- 负责人：陈虹汛（主）+ wfy（协）
- 目标：统一调度 interviewer、diagnosis、planner 三个智能体
- 当前阶段：MVP（单进程多图）
## 1. 当前能力（MVP）
- 提供最小可运行 LangGraph 编排流程：`interviewer -> diagnosis -> planner -> aggregate`
- 在每个子阶段输出后执行 schema 校验（`shared/contracts/*.json`）
- 暂用 mock 子流程，优先打通“可运行 + 可校验 + 可调试”的基础骨架
- 已输出可观测性元信息：`request_id`、节点耗时（`node_timings_ms`）、失败节点（`failed_node`）、重试日志（`retry_logs`）
## 2. 目录结构
- `state.py`：编排状态定义
- `nodes.py`：节点实现（当前为 mock + schema 校验）
- `graph.py`：LangGraph 编排图
- `service.py`：FastAPI 服务入口
- `tests/test_orchestrator_smoke.py`：最小 smoke 测试
## 3. 本地运行
1) 安装依赖：
```bash
python3 -m pip install -r algorithms/agents/requirements.txt
```
2) 启动服务：
```bash
python3 -m uvicorn algorithms.agents.orchestrator.service:app --host 127.0.0.1 --port 9010 --reload
```
3) 健康检查：
```bash
curl -sS http://127.0.0.1:9010/health
```
4) invoke 示例：
```bash
curl -sS -X POST http://127.0.0.1:9010/invoke \
  -H "Content-Type: application/json" \
  -d '{"user_id":"1001","target_job_title":"后端开发工程师"}'
```
## 4. 下一步
- 将 mock interviewer/diagnosis/planner 节点替换为真实子图或 HTTP 调用
- 基于当前可观测性字段接入统一日志/监控（例如 API 网关链路追踪）
