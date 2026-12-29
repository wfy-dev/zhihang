# 职航管理系统 - API接口梳理文档

## 项目概述

职航管理系统是一个基于Vue3的后台管理平台，主要用于人力资源市场的监管、企业资质审核、客诉仲裁、市场监控等功能。

### 技术栈
- **前端框架**: Vue 3 (Composition API)
- **UI组件库**: Element Plus
- **状态管理**: Pinia
- **路由管理**: Vue Router
- **HTTP客户端**: Axios
- **构建工具**: Vite
- **样式预处理**: SCSS

### 项目结构
```
src/
├── api/                 # API接口定义
├── assets/              # 静态资源
├── layout/              # 布局组件
├── router/              # 路由配置
├── store/               # 状态管理
├── utils/               # 工具函数
├── views/               # 页面组件
└── main.js              # 入口文件
```

---

## API接口分类

### 1. 认证模块 (auth.js)

| 接口名称 | 方法 | URL | 描述 | 参数 |
|---------|------|-----|------|------|
| login | POST | `/auth/login` | 用户登录 | `{ username, password }` |
| logout | POST | `/auth/logout` | 退出登录 | 无 |
| getUserInfo | GET | `/auth/info` | 获取当前用户信息 | 无 |
| changePassword | POST | `/auth/change-password` | 修改密码 | `{ oldPassword, newPassword }` |

### 2. 企业管理模块 (company.js)

| 接口名称 | 方法 | URL | 描述 | 参数 |
|---------|------|-----|------|------|
| auditCompany | POST | `/admin/company/audit` | 企业资质审核一键联动变更 | `{ companyId, action, reason }` |
| getCompanyList | POST | `/admin/company/list` | 分页查询企业列表 | `{ pageNum, pageSize, companyName, creditCode, industry, authStatus }` |
| getCompanyAuditPage | POST | `/admin/company/audit/list` | 分页查询企业审核列表 | 查询参数 |
| getCompanyDetail | GET | `/admin/company/detail/:companyId` | 获取企业资质详情 | 路径参数: `companyId` |
| approveCompany | POST | `/admin/company/audit/approve` | 审核通过企业 | `{ companyId, auditRemark }` |
| rejectCompany | POST | `/admin/company/audit/reject` | 审核驳回企业 | `{ companyId, rejectReason }` |
| getCompanyAuditHistory | GET | `/admin/company/audit/history/:companyId` | 获取企业审核历史 | 路径参数: `companyId` |
| blacklistCompany | POST | `/admin/company/blacklist/:companyId` | 企业拉黑下线 | 路径参数: `companyId`, 查询参数: `reason` |
| getCompanyCreditRanking | GET | `/admin/company-credit/ranking` | 企业信用评级排行 | `{ pageNum, pageSize, companyName, creditCode, minCreditScore, maxCreditScore, sortBy, sortOrder }` |
| getCompanyCreditHistory | GET | `/admin/company-credit/history/:companyId` | 企业信用扣分历史 | 路径参数: `companyId` |
| adjustCompanyCredit | POST | `/admin/company-credit/adjust` | 企业信用人工干预 | `{ companyId, adjustScore, reason }` |

### 3. 客诉管理模块 (complaint.js)

| 接口名称 | 方法 | URL | 描述 | 参数 |
|---------|------|-----|------|------|
| getComplaintList | POST | `/admin/complaint/list` | 客诉工单分页列表 | `{ pageNum, pageSize, status, targetType, startTime, endTime }` |
| getComplaintDetail | GET | `/admin/complaint/detail/:complaintId` | 获取客诉详情 | 路径参数: `complaintId` |
| submitArbitration | POST | `/admin/complaint/arbitrate` | 提交仲裁与惩戒 | `{ complaintId, verdict, shouldBanJob, deductScore }` |

### 4. 岗位管理模块 (job.js)

| 接口名称 | 方法 | URL | 描述 | 参数 |
|---------|------|-----|------|------|
| getJobRegulateList | POST | `/admin/job-regulate/list` | 岗位监管分页检索 | `{ pageNum, pageSize, jobTitle, companyName, status, salaryMin, salaryMax, city, sortBy, sortOrder }` |
| banJob | POST | `/admin/job-regulate/ban` | 岗位违规下架 | `{ jobId, violationType, banReason }` |
| getJobBanHistory | GET | `/admin/job-regulate/ban-history/:jobId` | 岗位下架历史 | 路径参数: `jobId` |

### 5. 市场监控模块 (monitor.js)

| 接口名称 | 方法 | URL | 描述 | 参数 |
|---------|------|-----|------|------|
| getMonitorAlertList | POST | `/admin/market-monitor/alerts/list` | 市场监控预警列表 | `{ pageNum, pageSize, severity, status, subjectType, startTime, endTime, keyword }` |
| getMonitorStatistics | GET | `/admin/market-monitor/statistics` | 市场监控统计指标 | 无 |
| batchBlockAlerts | POST | `/admin/market-monitor/alerts/batch-block` | 批量断流/封禁 | `{ alertIds[], action, reason }` |
| immediateBlockAlert | POST | `/admin/market-monitor/alerts/immediate-block` | 立即断流 | `{ alertId, reason }` |
| markAsFalsePositive | POST | `/admin/market-monitor/alerts/mark-false-positive` | 标记误报 | `{ alertId, reason }` |
| getAlertDetail | GET | `/admin/market-monitor/alerts/detail/:alertId` | 获取预警详情 | 路径参数: `alertId` |

### 6. 求职者管理模块 (seeker.js)

| 接口名称 | 方法 | URL | 描述 | 参数 |
|---------|------|-----|------|------|
| getSeekerPage | POST | `/admin/seeker-monitor/list` | 求职者分页列表 | `{ pageNum, pageSize, username, school, education, status, startTime, endTime, activityLevel, minBehaviorCount }` |
| getSeekerDetail | GET | `/admin/seeker-monitor/detail/:userId` | 获取求职者详情 | 路径参数: `userId` |
| getSeekerTimeline | GET | `/admin/seeker-monitor/timeline/:userId` | 获取求职者行为时间线 | 路径参数: `userId` |
| getSeekerActivity | GET | `/admin/seeker-monitor/activity/:userId` | 获取求职者活跃度 | 路径参数: `userId` |
| changeAccountStatus | POST | `/admin/seeker-monitor/status` | 求职者风控状态变更 | `{ userId, action, reason, frozenExpire }` |
| detectAbnormalBehavior | POST | `/admin/seeker-monitor/detect/:userId` | 检测异常行为 | 路径参数: `userId` |
| triggerAutoUnfreeze | POST | `/admin/seeker-monitor/auto-unfreeze` | 触发自动解封 | 无 |
| getSeekerOperationLogs | GET | `/admin/seeker-monitor/operation-logs/:userId` | 获取操作日志 | 路径参数: `userId` |

### 7. 系统管理模块

| 接口名称 | 方法 | URL | 描述 | 参数 |
|---------|------|-----|------|------|
| getSystemMenus | GET | `/admin/system/menus` | 获取系统菜单树 | 无 |

---

## 数据流说明

### 请求流程
1. **Token认证**: 所有请求自动携带 `Authorization: Bearer {token}` 头
2. **基础URL**: 通过环境变量 `VITE_APP_BASE_API` 配置，默认为 `/api`
3. **超时设置**: 请求超时时间为 10 秒
4. **响应处理**: 成功状态码为 `0` 或 `200`，失败时显示错误信息

### 权限控制
- **路由权限**: 通过后端动态菜单控制，登录后调用 `/admin/system/menus` 获取权限树
- **按钮权限**: 使用自定义指令 `v-auth` 控制按钮显示/隐藏
- **缓存机制**: 菜单数据缓存至 sessionStorage，有效期30分钟

### 错误处理
- **401未授权**: 自动清除token并跳转登录页
- **业务错误**: 显示后端返回的错误信息
- **网络错误**: 显示网络请求错误提示

---

## 核心业务逻辑

### 企业资质审核流程
```
待审核企业 → 管理员审阅 → 通过/驳回 → 联动HR账号状态 → 记录审计流水
```

### 客诉仲裁流程
```
客诉工单 → 管理员审阅证据 → 下发仲裁 → 岗位下架(可选) → 信用扣分 → 通知双方 → 记录日志
```

### 市场监控流程
```
异常检测 → 生成预警 → 管理员处理 → 断流/封禁/忽略 → 记录处置结果
```

### 求职者风控流程
```
行为监控 → 异常检测 → 管理员干预 → 状态变更(冻结/解封) → 记录操作日志
```

---

## 开发指南

### 环境配置
```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 预览构建结果
npm run preview
```

### 新增API接口
1. 在 `src/api/` 目录下创建或编辑对应模块文件
2. 使用 `request` 工具函数封装接口
3. 在组件中导入并调用API函数

### 路由配置
- 静态路由: 在 `src/router/index.js` 中配置
- 动态路由: 通过后端菜单接口自动生成

### 状态管理
- 用户状态: `src/store/user.js`
- 权限状态: `src/store/permission.js`

---

## 注意事项

1. **高危操作**: 企业认证、信用调整、岗位下架等操作需要相应权限
2. **数据一致性**: 审核、仲裁等操作会联动多个表的状态更新
3. **审计留痕**: 所有重要操作都会记录到 operation_logs 表
4. **缓存策略**: 菜单缓存30分钟后自动失效，需重新获取
5. **错误处理**: 接口调用建议使用 try-catch 捕获异常

---

## 版本信息

- **项目名称**: 职航管理系统
- **当前版本**: 1.0.0
- **技术栈版本**: Vue 3.x, Element Plus 2.x, Vite 5.x
- **文档更新时间**: 2026年5月25日