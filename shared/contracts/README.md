# shared/contracts
- 用途：定义前后端、推荐、智能体之间共享的数据结构与接口契约。
- 负责人：陈虹汛（主）+ wfy（协）
- 规则：变更需双人评审并同步通知受影响模块。

## v1 契约文件
- `interview-exp-recommend-request.v1.schema.json`
  - 面经推荐引擎请求契约（目标岗位、短板维度、技能、分页参数）
- `interview-exp-recommend-response.v1.schema.json`
  - 面经推荐引擎响应契约（推荐列表、推荐理由、统计信息）
- `interview-session-record.v1.schema.json`
  - AI 面试会话记录契约（逐题记录、维度得分、对话转写）
- `diagnosis-report.v1.schema.json`
  - 能力诊断报告契约（短板分析、建议清单、画像更新）
- `learning-path.v1.schema.json`
  - 学习路径契约（按周任务、里程碑、预期提升）
- `interview-chat-session-create.v1.schema.json`
  - 对话式面试创建会话请求契约（岗位、模式、request_id）
- `interview-chat-message.v1.schema.json`
  - 对话式面试消息提交请求契约（answer）
- `interview-chat-session-state.v1.schema.json`
  - 对话式面试会话状态快照契约（消息流、阶段、统计、实时反馈）
- `interview-chat-finalize.v1.schema.json`
  - 对话式面试 finalize/report 响应契约（会话产物、诊断与学习路径聚合）

## 版本约定
- 命名格式：`<contract-name>.v<major>.schema.json`
- 字段新增优先保持向后兼容，不允许在同一 major 内删除必填字段。
- 任何跨模块字段变更都必须同步更新调用方文档与示例请求。
