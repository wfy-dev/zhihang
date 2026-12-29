# web-hr（企业 HR 端）
## 1. 已完成联调范围
- HR 登录/注册与鉴权守卫（支持 `hr`/`admin`）
- 招聘管理页（`/recruit`）：
  - HR 看板指标展示（在线岗位、投递漏斗等）
  - 发布岗位
  - 岗位列表查询与状态更新
  - 投递列表筛选（按岗位/状态）
  - 投递状态流转（reviewing / interview / offer / hired / rejected 等）
- 人才洞察页（`/insight`）：
  - 投递状态分布、热门岗位投递量
  - 岗位类别与城市分布
  - 匹配分统计（平均分、高匹配占比）
- 招聘效果分析页（`/effect`）：
  - 招聘漏斗（各阶段人数与转化率）
  - 岗位效果排名（投递量、通过率）
  - 最近投递动态与处理时长
- 通知中心（`/notifications`）：
  - 通知分页与已读筛选
  - 单条已读与全部已读
- 待办中心（`/todos`）：
  - 新建待办
  - 待办分页、筛选与状态流转

## 2. 启动方式
1. 安装依赖：
   - `pnpm --dir apps/web-hr install`
2. 启动开发环境：
   - `pnpm --dir apps/web-hr dev`
3. 构建验证：
   - `pnpm --dir apps/web-hr build`

## 3. 环境变量
- `VITE_API_BASE_URL`：后端地址，默认 `http://127.0.0.1:8080/api`

## 4. 当前接口依赖
- 认证：`/api/auth/login`、`/api/auth/register`、`/api/auth/me`
- 看板：`/api/dashboard/hr`
- 岗位：`/api/jobs`、`/api/jobs/{job_id}/status`
- 投递：`/api/applications`（含 `job_id`/`status` 筛选）、`/api/applications/{application_id}`、`/api/applications/{application_id}/status`
- 通知：`/api/notifications`、`/api/notifications/{notification_id}/read`、`/api/notifications/read-all`
- 待办：`/api/todos`、`/api/todos/{todo_id}/status`

## 5. 后续待完善（非推荐引擎/智能体）
- AI 训练与智能体相关模块按团队计划单独推进，本 README 仅覆盖公共招聘链路
