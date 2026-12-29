# api-gateway（后端 API 网关）
## 1. 模块目标
为求职者端和 HR 端提供统一的本地开发 API 入口，当前已实现：
- 登录与注册（PostgreSQL 持久化）
- 简历上传与解析
- 用户画像保存与回读（DB持久化）
- 岗位发布、查询与状态管理
- 岗位收藏与取消收藏
- 投递创建、投递列表、状态流转与日志查询
- 求职者/HR 看板聚合
- 通知中心与待办中心
- 健康检查接口
- 相似用户推荐：基于用户能力画像（五维能力分数 + 技能标签 + 学历）计算余弦相似度，返回 Top-K 相似用户
- 协同推荐岗位：聚合相似用户群的投递与收藏行为，生成热门岗位推荐（自动剔除当前用户已交互岗位）
- 协同推荐面经：聚合相似用户群的面经收藏行为，生成面经推荐（自动剔除当前用户已收藏面经）

## 2. 本地启动(windows系统需要把命令中的"python3"换成"python")

1. 安装依赖：
   - `python3 -m pip install -r requirements.txt`
2. 初始化环境变量（可选）：
   - 从 `.env.example` 复制为 `.env` 并按需修改
3. 初始化数据库（PostgreSQL）：
   - `psql -h 127.0.0.1 -p 5432 -U zhihang -d zhihang -f ../../001_init_schema.sql`
4. 启动服务：
   - `python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload`

## 3. 核心接口
- `GET /api/health`：服务健康检查
- `POST /api/auth/register`：账号注册（用户名 + 密码 + 邮箱/手机号，`role_type` 支持 `job_seeker`/`hr`）
- `POST /api/auth/login`：账号登录（用户名/邮箱/手机号 + 密码）
- `GET /api/auth/me`：读取当前登录用户信息
- `POST /api/resume/parse`：上传简历并返回结构化解析结果
- `POST /api/resume/profile`：保存编辑后的画像（写入 `resumes`、`resume_parsed`、`job_seeker_profiles`）
- `GET /api/resume/profile/latest`：读取最近一次保存画像（DB）
- `GET /api/resume/list`：读取当前用户简历列表
- `GET /api/resume/{resume_id}`：读取指定简历详情
- `PATCH /api/resume/{resume_id}/default`：设置默认简历
- `GET /api/profile/me`：读取当前用户画像信息
- `POST /api/profile/update`：更新当前用户画像信息
- `POST /api/jobs`：HR/管理员发布岗位
- `PUT /api/jobs/{job_id}`：HR/管理员编辑岗位
- `PATCH /api/jobs/{job_id}/status`：HR/管理员更新岗位状态
- `GET /api/jobs`：岗位列表（求职者仅可见已发布岗位）
- `GET /api/jobs/{job_id}`：岗位详情
- `POST /api/jobs/{job_id}/favorite`：求职者收藏岗位
- `DELETE /api/jobs/{job_id}/favorite`：求职者取消收藏
- `GET /api/jobs/favorites`：求职者收藏岗位列表
- `POST /api/jobs/{job_id}/apply`：求职者投递岗位（支持指定简历或自动选择默认简历）
- `GET /api/applications/my`：求职者查看我的投递
- `GET /api/applications`：HR/管理员查看投递列表（支持 `status`、`job_id`、分页筛选，HR仅可见自己岗位）
- `GET /api/applications/{application_id}`：查看投递详情与状态日志（投递者本人/岗位所属HR/管理员）
- `PATCH /api/applications/{application_id}/status`：HR/管理员更新投递状态并写入日志
- `GET /api/dashboard/jobseeker`：求职者看板聚合（指标、推荐岗位、最近投递、公告、通知/待办计数）
- `GET /api/dashboard/hr`：HR看板聚合（岗位与投递漏斗、公告、通知/待办计数）
- `GET /api/notifications`：通知列表（支持已读筛选和分页）
- `PATCH /api/notifications/{notification_id}/read`：标记单条通知已读
- `PATCH /api/notifications/read-all`：标记全部通知已读
- `GET /api/todos`：待办列表（支持状态筛选和分页）
- `POST /api/todos`：创建待办
- `PATCH /api/todos/{todo_id}/status`：更新待办状态
- `POST /api/agents/interview-workflow`：触发智能体编排闭环（面试会话 -> 能力诊断 -> 学习路径），并返回节点耗时/失败节点/重试日志等可观测性信息
- `POST /api/v1/recommend/similar-users`：相似用户推荐（求职者不传 user_id 默认查自己，HR 传 user_id 查指定用户）
- `POST /api/v1/recommend/similar-users/jobs`：协同推荐岗位
- `POST /api/v1/recommend/similar-users/interviews`：协同推荐面经
## 4. 说明
- 除 `GET /api/health`、登录注册与简历解析外，其余业务接口均需携带 `Authorization: Bearer <token>`。
- 当前解析能力为“最小可联调版本”，偏向文本规则抽取，优先保证联调闭环。
- 当前简历解析支持：`.txt`、`.md`、`.pdf`、`.docx`（其余格式会返回 400）。
- 智能体编排接口依赖 `algorithms/agents` 模块；依赖缺失或模块加载失败时会返回 503。
- 智能体编排接口会尝试将结果落库到 `interview_sessions`、`qa_records`、`interview_reports`、`study_plans`、`study_plan_tasks`，并写入 `operation_logs` 链路日志。
- 若编排执行成功但落库失败，接口仍返回主结果，同时将 `status` 降级为 `partial` 并在 `errors` 中追加落库失败信息。
- 后续可替换为 OCR / LLM / 文档解析组件提升准确率。
