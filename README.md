# 职航（Zhihang）项目仓库
## 1. 项目简介
职航是一个 AI 驱动的智能求职生态系统，覆盖求职者端、企业 HR 端、平台治理与算法扩展能力。
当前仓库用于团队协作开发与阶段性交付。

## 2. 当前已打通的公共能力（包含智能体体系）
- 统一认证：注册、登录、当前用户信息（`/api/auth/*`）
- 简历与画像：解析、保存、历史读取、默认简历切换（`/api/resume/*`、`/api/profile/*`）
- 招聘主链路：HR 发岗位、求职者投递、HR 拉取投递并更新状态（`/api/jobs/*`、`/api/applications/*`）
- 看板聚合：求职者看板、HR 看板（`/api/dashboard/*`）
- 通知与待办后端能力：`/api/notifications/*`、`/api/todos/*`
- 前端可视化联调页：
  - 求职者端：登录/注册、首页看板、岗位列表与详情、收藏/投递、投递进度日志、通知中心、待办中心、简历与画像管理
  - HR 端：登录/注册、招聘管理（发岗位、岗位列表、投递列表、状态流转）、人才洞察、招聘效果分析、通知中心、待办中心
- AI 面试官智能体（`interview-backend`）：基于大语言模型的 AI 模拟面试、音视频处理与面试记录诊断

## 3. 快速启动（本地联调）
1. 初始化数据库（PostgreSQL）：
   - `psql -h 127.0.0.1 -p 5432 -U zhihang -d zhihang -f scripts/db/postgresql/001_init_schema.sql`
2. 启动后端（需分别启动网关和面试官）：
   - 网关与核心业务大单体：`python3 -m uvicorn app.main:app --app-dir apps/api-gateway --host 127.0.0.1 --port 8080 --reload`
   - AI 面试官：`python3 -m uvicorn app.main:app --app-dir apps/zhihang-agent-interview/interview-backend --host 127.0.0.1 --port 8001 --reload`
3. 启动三端前端：
   - 推荐在仓库根目录执行：`npm run dev`
   - 启动后先进入产品页：`http://127.0.0.1:5174/`
   - 产品页通过角色下拉跳转到求职者端、企业 HR 端、后台管理端各自登录页
   - 也可分别启动：`npm run dev:jobseeker`、`npm run dev:hr`、`npm run dev:admin`
4. 健康检查：
   - `curl -sS http://127.0.0.1:8080/api/health`

## 4. 仓库使用说明（先读）
- 分工与提交流程：`团队分工与Gitee协作规范.md`
- 仓库目录解释：`代码仓库结构说明.md`
- 团队模板文档：`docs/team/`
- 环境与依赖：`docs/operations/环境与依赖说明.md`

## 5. 目录总览
- `apps/`：应用层（前端 + 网关与核心业务后端）
- `algorithms/`：推荐系统与智能体模块
- `shared/`：跨模块共享代码
- `tests/`：测试代码
- `docs/`：项目文档
- `scripts/`：自动化脚本

## 6. 开发约束（摘要）
- 禁止直接推送 `main`、`develop`
- 开发前必须先建 issue
- 新增目录必须同步更新 `代码仓库结构说明.md`
- MR 合并前必须完成自测与说明补全
