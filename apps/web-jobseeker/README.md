# web-jobseeker（求职者端）
## 1. 已完成联调范围
- 登录/注册与鉴权守卫（基于 `/api/auth/*`）
- 首页仪表盘（`/app/home`）：
  - 看板指标、推荐岗位、最近投递、系统公告
  - 收藏岗位、直接投递
- 岗位页（`/app/jobs`）：
  - 关键词/城市/类别筛选
  - 岗位详情、收藏/取消收藏、投递
  - 我的投递记录与状态日志详情
- 智能面试联调页（`/app/interview`）：
  - 调用 `/api/agents/interview-workflow` 触发 interviewer → diagnosis → planner 闭环
  - 可视化查看面试会话、诊断报告、学习路径与节点耗时
  - 展示 retry_logs 详情（节点、重试次数、状态、耗时、错误、时间）
  - 调用 `/api/agents/interview-workflow/history` 加载服务端分页执行历史，并支持一键回载历史结果
  - 同页保留投递进度筛选与状态日志查看
- 通知中心（`/app/community`）：
  - 通知列表分页
  - 单条已读与全部已读
- 待办中心（`/app/career`）：
  - 新增待办
  - 待办分页、状态筛选与状态流转
- 简历与画像页（`/app/profile`）：
  - 简历解析、画像编辑、画像保存、加载最近保存
  - 已保存简历列表、详情查看、设置默认简历

## 2. 启动方式
1. 安装依赖：
   - `pnpm --dir apps/web-jobseeker install`
2. 启动开发环境：
   - `pnpm --dir apps/web-jobseeker dev`
3. 构建验证：
   - `pnpm --dir apps/web-jobseeker build`

## 3. 环境变量
- `VITE_API_BASE_URL`：后端地址，默认 `http://127.0.0.1:8080/api`

## 4. 当前接口依赖
- 认证：`/api/auth/login`、`/api/auth/register`、`/api/auth/me`
- 看板：`/api/dashboard/jobseeker`
- 岗位：`/api/jobs`、`/api/jobs/{job_id}/favorite`、`/api/jobs/{job_id}/apply`
- 投递：`/api/applications/my`、`/api/applications/{application_id}`
- 智能体：`/api/agents/interview-workflow`、`/api/agents/interview-workflow/history`
- 通知：`/api/notifications`、`/api/notifications/{notification_id}/read`、`/api/notifications/read-all`
- 待办：`/api/todos`、`/api/todos/{todo_id}/status`
- 简历与画像：`/api/resume/parse`、`/api/resume/profile`、`/api/resume/profile/latest`、`/api/resume/list`、`/api/resume/{resume_id}`、`/api/resume/{resume_id}/default`

## 5. 后续待完善（非推荐引擎/智能体）
- 推荐引擎与智能体相关页面仍按团队规划独立推进，本 README 聚焦公共能力链路
