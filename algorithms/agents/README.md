# algorithms/agents
## 1. 目录目标
- 本目录用于承载多智能体纯代码实现（LangGraph/LangChain）。
- 当前阶段（MVP）采用“单进程多图”模式，先打通流程再拆分微服务。
## 2. 当前提供内容
- `common/`：公共基础组件（LLM 工厂、schema 校验、能力维度标准化）
- `orchestrator/`：最小可运行编排器（mock interviewer/diagnosis/planner 子流程）
- `interviewer/`、`diagnosis/`、`planner/`：业务智能体子目录（后续按计划实现）
## 3. 安装依赖
```bash
python3 -m pip install -r algorithms/agents/requirements.txt
```
## 4. 启动 orchestrator MVP
```bash
python3 -m uvicorn algorithms.agents.orchestrator.service:app --host 127.0.0.1 --port 9010 --reload
```
## 5. 快速检查
```bash
python3 -m unittest discover -s algorithms/agents/orchestrator/tests -p "test_*.py"
```

