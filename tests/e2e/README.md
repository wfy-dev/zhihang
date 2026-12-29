# e2e tests
- 放置关键业务流程端到端测试。

## 当前实现
- 使用 Playwright 执行真实浏览器端到端测试。
- 已覆盖：
  - 求职端：登录 → 首页 → 智能岗位页筛选 → 岗位详情 → 收藏状态切换
  - HR端：登录 → AI训练中心创建待办 → 待办状态流转（pending/completed）→ 招聘效果分析页

## 目录
- `tests/e2e/playwright.config.ts`：Playwright 配置
- `tests/e2e/tests/jobseeker.spec.ts`：求职端链路
- `tests/e2e/tests/hr.spec.ts`：HR端链路

## 运行前准备
1) 安装依赖：
   - `pnpm --dir tests/e2e install`
2) 安装浏览器：
   - `pnpm --dir tests/e2e exec playwright install chromium`
3) 设置账号密码（通过环境变量，避免写入代码）：
   - `JOBSEEKER_ACCOUNT`
   - `JOBSEEKER_PASSWORD`
   - `HR_ACCOUNT`
   - `HR_PASSWORD`
4) 确保 API 网关可用（默认 `http://127.0.0.1:8080/api`）

## 执行命令
- 全量执行：
  - `pnpm --dir tests/e2e test`
- 求职端：
  - `pnpm --dir tests/e2e test:jobseeker`
- HR端：
  - `pnpm --dir tests/e2e test:hr`
- 可视化报告：
  - `pnpm --dir tests/e2e report`

## 可选环境变量
- `JOBSEEKER_BASE_URL`（默认 `http://127.0.0.1:5173`）
- `HR_BASE_URL`（默认 `http://127.0.0.1:5174`）
- `E2E_START_SERVERS`：默认会自动启动两个前端；设置为 `false` 则跳过自动启动
