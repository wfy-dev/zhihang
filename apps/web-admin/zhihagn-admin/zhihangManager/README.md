# 智航管理系统（zhihangManager）API 接口文档

## 项目概述

**智航管理系统**是一个基于 Spring Boot 3 的后台管理系统，提供了企业资质审核、信用管理、客诉仲裁、岗位监管、求职者管理、市场监控与风控等核心业务功能。

### 技术栈

| 组件 | 技术选型 |
|------|----------|
| 基础框架 | Spring Boot 3.1.5（Java 17） |
| 数据访问 | MyBatis-Plus 3.5.4 |
| 数据库 | PostgreSQL |
| 缓存 | Redis |
| 安全认证 | Spring Security + JWT（jjwt 0.11.5） |
| API 文档 | Knife4j 4.3.0（OpenAPI 3） |
| 工具库 | Lombok |

### 项目结构

```
src/main/java/gzu/org/zhihangmanager/
├── annotation/          # 自定义注解（@RateLimit 限流注解）
├── common/              # 通用组件（Result 统一响应、JWT 工具、异常处理）
├── config/              # 配置类（Security、Redis、MyBatis-Plus、定时任务等）
├── controller/          # 控制器层
│   ├── admin/           # 后台管理接口（企业、信用、客诉、岗位、求职者、市场监控）
│   │   ├── dto/         # 请求参数对象
│   │   └── vo/          # 响应视图对象
│   └── auth/            # 认证接口（登录、退出、修改密码）
├── domain/              # 数据实体层
├── interceptor/         # 拦截器（限流拦截器）
├── mapper/              # MyBatis Mapper 接口
├── security/            # Spring Security 过滤器
├── service/             # 服务层接口与实现
├── util/                # 工具类
└── vo/                  # 通用视图对象（菜单、路由）
```

---

## 统一响应格式

所有接口均使用 `Result<T>` 统一包装返回：

```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {}
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| code | Integer | 状态码：200-成功，其他-失败 |
| msg | String | 响应消息 |
| data | T | 响应数据（泛型） |

---

## 安全认证说明

- 认证方式：`Authorization: Bearer <JWT Token>`
- 除登录接口（`/api/auth/login`）和 API 文档外，所有接口都需要携带有效 JWT Token
- 使用 `@PreAuthorize` 注解实现细粒度权限控制，各接口所需权限见下文

### 权限码总览

| 权限码 | 所属模块 | 说明 |
|--------|----------|------|
| `sys:company:audit` | 企业审核 | 查看企业列表与详情 |
| `sys:company:audit_action` | 企业审核 | 执行审核通过/驳回（高危） |
| `sys:company:blacklist` | 企业审核 | 企业拉黑/下线（高危） |
| `sys:company:credit` | 企业信用 | 查看信用排行与历史 |
| `sys:company:adjust_credit` | 企业信用 | 人工调整信用分（高危） |
| `sys:complaint:arbitration` | 客诉仲裁 | 查看客诉列表与详情 |
| `sys:complaint:verdict` | 客诉仲裁 | 下发仲裁裁决（高危） |
| `sys:job:audit` | 岗位监管 | 查看岗位监管列表与历史 |
| `sys:job:ban` | 岗位监管 | 强制下架岗位（高危） |
| `sys:seeker:list` | 求职者管理 | 查看求职者列表与详情 |
| `sys:seeker:status` | 求职者管理 | 变更账号风控状态（高危） |
| `sys:seeker:behavior` | 求职者管理 | 查看行为记录与时光轴 |
| `sys:market:view` | 市场监控 | 查看预警大盘 |
| `sys:market:block` | 市场监控 | 一键断流封杀（高危） |
| `sys:market:resolve` | 市场监控 | 解除预警/误报处理 |
| `sys:user:add` | 系统管理 | 测试用高精权限 |

---

## 一、认证模块（Auth）

**Base URL**: `/api/auth`

### 1.1 用户登录

```
POST /api/auth/login
```

**权限**: 无需认证

**请求参数** (`LoginDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | String | 是 | 用户名 |
| password | String | 是 | 密码 |

**响应**: `Result<String>` — JWT Token 字符串

**错误码**:
- 401: 用户名或密码错误
- 401: 账号已被封禁

---

### 1.2 用户退出

```
POST /api/auth/logout
```

**权限**: 需登录

**响应**: `Result<String>`

> 说明：JWT 为无状态令牌，退出时前端应清除本地 Token；后端通过 Redis 黑名单机制支持强制下线。

---

### 1.3 修改密码

```
POST /api/auth/change-password
```

**权限**: 需登录

**请求参数** (`ChangePasswordDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| oldPassword | String | 是 | 旧密码 |
| newPassword | String | 是 | 新密码（不少于6位） |

**响应**: `Result<String>`

**错误码**:
- 401: 未登录
- 400: 原密码错误 / 新密码长度不足

---

### 1.4 获取当前用户信息

```
GET /api/auth/info
```

**权限**: 需登录（携带有效 JWT）

**响应**: `Result<String>`

---

## 二、系统管理模块（System）

**Base URL**: `/api/admin/system`

### 2.1 获取动态路由菜单

```
GET /api/admin/system/menus
```

**权限**: 需登录

**响应**: `Result<UserRouterVO>`

`UserRouterVO`：

| 字段 | 类型 | 说明 |
|------|------|------|
| menus | List\<MenuVO\> | 菜单树，用于前端动态路由 |
| buttonPerms | List\<String\> | 按钮权限标识列表 |

`MenuVO`：

| 字段 | 类型 | 说明 |
|------|------|------|
| permId | Integer | 菜单ID |
| permName | String | 菜单名称 |
| permCode | String | 权限标识/路由路径 |
| parentId | Integer | 父节点ID（顶级为0） |
| type | String | 类型：menu / button |
| sortOrder | Integer | 排序号 |
| children | List\<MenuVO\> | 子菜单（递归） |

---

### 2.2 高精权限测试

```
GET /api/admin/system/test-high-precision
```

**权限**: `sys:user:add`

**响应**: `Result<String>`

---

## 三、企业资质审核管理（Company Admin）

**Base URL**: `/api/admin/company`

### 3.1 企业多条件分页列表

```
POST /api/admin/company/list
```

**权限**: `sys:company:audit`

**请求参数** (`CompanyQueryDTO`):

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| pageNum | Integer | 否 | 1 | 页码 |
| pageSize | Integer | 否 | 10 | 每页条数 |
| companyName | String | 否 | — | 企业名称（模糊搜索） |
| creditCode | String | 否 | — | 统一社会信用代码 |
| industry | String | 否 | — | 行业类型 |
| authStatus | String | 否 | — | 审核状态：pending / approved / rejected |

**响应**: `Result<Page<Company>>`

`Company` 关键字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| companyId | Long | 企业ID |
| name | String | 企业名称 |
| creditCode | String | 信用代码 |
| logoUrl | String | Logo URL |
| industry | String | 行业类型 |
| size | String | 企业规模 |
| city | String | 所在城市 |
| address | String | 详细地址 |
| description | String | 企业简介 |
| authStatus | String | 认证状态（pending/approved/rejected） |
| creditScore | Integer | 企业信用分 |
| createdAt | Date | 申请时间 |

> 排序：按 `created_at DESC` 倒序，新申请优先。

---

### 3.2 企业资质深度详情

```
GET /api/admin/company/detail/{companyId}
```

**权限**: `sys:company:audit`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| companyId | Long | 企业ID |

**响应**: `Result<CompanyDetailVO>` — 包含企业基础数据、HR 关联信息、历史驳回原因等。

---

### 3.3 企业资质审核（通过/驳回）

```
POST /api/admin/company/audit
```

**权限**: `sys:company:audit_action`（高危）

**请求参数** (`CompanyAuditDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| companyId | Long | 是 | 企业ID |
| action | String | 是 | 审核动作：approved / rejected |
| reason | String | 否 | 驳回原因（rejected 时必填） |

**响应**: `Result<Void>`

**业务流程**:
- **通过**：更新企业为 `approved` → 批量激活旗下 HR 账号 → 授权登录与发岗
- **驳回**：更新企业为 `rejected` → 锁定旗下 HR 账号 → 写入 `audit_records` 留痕

---

### 3.4 企业拉黑/下线

```
POST /api/admin/company/blacklist/{companyId}
```

**权限**: `sys:company:blacklist`（高危）

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| companyId | Long | 企业ID |

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| reason | String | 是 | 拉黑/下架原因 |

**响应**: `Result<Void>`

**业务流程**: 将已通过企业强制变更为 `rejected` → 联动封禁 HR → 下架该企业所有岗位。

---

## 四、企业信用管理（Company Credit）

**Base URL**: `/api/admin/company-credit`

### 4.1 企业信用排行榜

```
GET /api/admin/company-credit/ranking
```

**权限**: `sys:company:credit`

**请求参数** (`CompanyCreditQueryDTO`):

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| pageNum | Integer | 否 | 1 | 页码 |
| pageSize | Integer | 否 | 10 | 每页条数 |
| companyName | String | 否 | — | 企业名称模糊搜索 |
| creditCode | String | 否 | — | 信用代码精确匹配 |
| creditScoreMin | Integer | 否 | — | 信用分下限 |
| creditScoreMax | Integer | 否 | — | 信用分上限 |
| sortBy | String | 否 | creditScore | 排序字段 |
| sortOrder | String | 否 | asc | 排序方向 |

**响应**: `Result<Page<CompanyCreditRankVO>>`

---

### 4.2 信用扣分历史流水

```
GET /api/admin/company-credit/history/{companyId}
```

**权限**: `sys:company:credit`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| companyId | Long | 企业ID |

**响应**: `Result<List<CreditChangeItemVO>>` — 按时间倒序，包含客诉裁决记录与管理员手动调分记录。

---

### 4.3 人工信用干预

```
POST /api/admin/company-credit/adjust
```

**权限**: `sys:company:adjust_credit`（高危）

**请求参数** (`CompanyCreditAdjustDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| companyId | Long | 是 | 企业ID |
| scoreChange | Integer | 是 | 加减分值（正数加分，负数减分） |
| reason | String | 是 | 调整原因 |

**响应**: `Result<Void>`

> 约束：调整后信用分必须在 0~100 之间，操作写入 `operation_logs` 审计。

---

## 五、客诉仲裁管理（Complaint Arbitration）

**Base URL**: `/api/admin/complaint`

### 5.1 客诉工单分页列表

```
POST /api/admin/complaint/list
```

**权限**: `sys:complaint:arbitration`

**请求参数** (`ComplaintQueryDTO`):

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| pageNum | Integer | 否 | 1 | 页码 |
| pageSize | Integer | 否 | 10 | 每页条数 |
| status | String | 否 | — | 状态：pending / processing / resolved / rejected |
| targetType | String | 否 | — | 目标类型：company / job / user / post |
| startTime | String | 否 | — | 开始时间 |
| endTime | String | 否 | — | 结束时间 |

**响应**: `Result<Page<ComplaintVO>>` — 包含举报人姓名和目标名称，按 `created_at` 倒序。

---

### 5.2 客诉证据链与对象详情

```
GET /api/admin/complaint/detail/{complaintId}
```

**权限**: `sys:complaint:arbitration`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| complaintId | Long | 客诉ID |

**响应**: `Result<ComplaintDetailVO>` — 包含证据（JSONB）、涉事企业信用分、岗位实时状态等。

---

### 5.3 一键下发仲裁（核心高危）

```
POST /api/admin/complaint/arbitrate
```

**权限**: `sys:complaint:verdict`（高危）

**请求参数** (`ComplaintArbitrationDTO`):

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| complaintId | Long | 是 | — | 客诉ID |
| verdict | String | 是 | — | 仲裁书内容 |
| shouldBanJob | Boolean | 否 | false | 是否下架岗位 |
| deductScore | Integer | 否 | 0 | 扣除信用分数 |

**响应**: `Result<Void>`

**业务流程**（5步事务联动）：
1. 更新 `complaints` 状态为 `resolved`，写入裁决结果
2. 若勾选下架 → 更新 `jobs` 状态为 `rejected`
3. 扣除企业信用分
4. 写入 `operation_logs` 审计留痕
5. 向求职者和 HR 双向发送站内信通知

---

## 六、岗位监管管理（Job Regulate）

**Base URL**: `/api/admin/job-regulate`

### 6.1 岗位监管分页检索

```
POST /api/admin/job-regulate/list
```

**权限**: `sys:job:audit`

**请求参数** (`JobRegulateQueryDTO`):

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| pageNum | Integer | 否 | 1 | 页码 |
| pageSize | Integer | 否 | 10 | 每页条数 |
| jobTitle | String | 否 | — | 岗位名称（模糊搜索） |
| companyName | String | 否 | — | 企业名称（模糊搜索） |
| status | String | 否 | — | 状态：active / closed / banned / expired |
| salaryMin | Integer | 否 | — | 薪资最小值 |
| salaryMax | Integer | 否 | — | 薪资最大值 |
| city | String | 否 | — | 城市 |
| sortBy | String | 否 | complaint_count | 排序字段 |
| sortOrder | String | 否 | desc | 排序方向 |

**响应**: `Result<Page<JobRegulateVO>>` — 默认按被举报次数降序。

---

### 6.2 岗位违规下架（高危）

```
POST /api/admin/job-regulate/ban
```

**权限**: `sys:job:ban`（高危）

**请求参数** (`JobBanDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| jobId | Long | 是 | 岗位ID |
| reason | String | 是 | 下架原因 |

**响应**: `Result<Void>`

**业务流程**:
1. 变更岗位状态为 `banned`
2. 向该企业所有 HR 发送站内信
3. 扣除企业信用分 15 分
4. 写入 `operation_logs` 审计留痕

---

### 6.3 下架处罚历史

```
GET /api/admin/job-regulate/ban-history/{jobId}
```

**权限**: `sys:job:audit`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| jobId | Long | 岗位ID |

**响应**: `Result<List<JobBanHistoryVO>>`

---

## 七、求职者管理（Job Seeker Admin）

**Base URL**: `/api/admin/seeker`

### 7.1 求职者多条件分页列表

```
POST /api/admin/seeker/list
```

**权限**: `sys:seeker:list`

**请求参数** (`JobSeekerQueryDTO`):

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| pageNum | Integer | 否 | 1 | 页码 |
| pageSize | Integer | 否 | 10 | 每页条数 |
| username | String | 否 | — | 用户名/真实姓名模糊搜索 |
| school | String | 否 | — | 毕业高校模糊筛选 |
| education | String | 否 | — | 最高学历：Bachelor / Master / PhD |
| status | String | 否 | — | 账户状态：active / frozen / banned |
| startTime | Date | 否 | — | 注册开始时间 |
| endTime | Date | 否 | — | 注册结束时间 |
| activityLevel | String | 否 | — | 活跃度等级：low / medium / high |
| activityDays | Integer | 否 | 14 | 活跃度统计天数 |
| minBehaviorCount | Integer | 否 | — | 最低行为次数阈值 |

**响应**: `Result<Page<SysUser>>`

---

### 7.2 求职者数字化画像详情

```
GET /api/admin/seeker/detail/{userId}
```

**权限**: `sys:seeker:list`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| userId | Long | 求职者用户ID |

**响应**: `Result<JobSeekerDetailVO>` — 包含主画像、五维能力雷达数据、大模型结构化简历快照。

---

### 7.3 变更账号风控状态（高危）

```
POST /api/admin/seeker/status
```

**权限**: `sys:seeker:status`（高危）

**请求参数** (`AccountStatusDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| userId | Long | 是 | 用户ID |
| status | String | 是 | 目标状态：active / frozen / banned |
| freezeDays | Integer | 否 | 冻结天数（frozen 时可选） |
| reason | String | 否 | 操作原因 |

**响应**: `Result<Void>`

**状态说明**:
- `active`：解封，清除冻结到期时间
- `frozen`：动态限时冻结，自动计算到期时间
- `banned`：永久封禁（不可逆）

---

### 7.4 用户行为记录

```
GET /api/admin/seeker/behavior/{userId}
```

**权限**: `sys:seeker:behavior`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| userId | Long | 求职者用户ID |

**响应**: `Result<List<UserBehaviorLog>>`

`UserBehaviorLog`：

| 字段 | 类型 | 说明 |
|------|------|------|
| logId | Long | 日志ID |
| userId | Long | 用户ID |
| actionType | String | 行为类型：view / search / share / collect / apply |
| targetType | String | 目标类型：job / experience / company / resource |
| targetId | Long | 目标ID |
| durationSeconds | Integer | 停留时长（秒） |
| actionTime | Date | 行为时间 |

---

### 7.5 行为时光轴（含实体名称）

```
GET /api/admin/seeker/timeline/{userId}
```

**权限**: `sys:seeker:behavior`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| userId | Long | 求职者用户ID |

**响应**: `Result<List<BehaviorTimelineVO>>` — 按时间倒序，最多返回 100 条，动态关联岗位名/公司名/文章标题。

---

### 7.6 用户活跃度等级

```
GET /api/admin/seeker/activity/{userId}
```

**权限**: `sys:seeker:behavior`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| userId | Long | 求职者用户ID |

**响应**: `Result<String>` — low / medium / high（基于最近7天行为次数计算）。

---

### 7.7 未处理异常预警

```
GET /api/admin/seeker/alerts
```

**权限**: `sys:seeker:list`

**响应**: `Result<List<Alert>>`

`Alert`：

| 字段 | 类型 | 说明 |
|------|------|------|
| alertId | Long | 预警ID |
| level | String | 级别：low / medium / high / critical |
| source | String | 来源：behavior_monitor / system_check / manual_report |
| message | String | 预警消息内容 |
| status | String | 状态：active / processing / resolved |
| createdAt | Date | 创建时间 |

---

### 7.8 用户操作日志

```
GET /api/admin/seeker/logs/{userId}
```

**权限**: `sys:seeker:behavior`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| userId | Long | 求职者用户ID |

**响应**: `Result<List<OperationLog>>`

`OperationLog`：

| 字段 | 类型 | 说明 |
|------|------|------|
| logId | Long | 日志ID |
| operatorId | Long | 操作人ID |
| action | String | 操作行为（freeze_account / unfreeze_account / ban_account 等） |
| targetType | String | 目标类型 |
| targetId | Long | 目标ID |
| details | Object | 操作详情（JSON） |
| ipAddress | String | IP地址 |
| createdAt | Date | 操作时间 |

---

### 7.9 手动触发异常检测

```
POST /api/admin/seeker/detect/{userId}
```

**权限**: `sys:seeker:status`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| userId | Long | 目标用户ID |

**响应**: `Result<Void>`

---

### 7.10 自动解封到期账号

```
POST /api/admin/seeker/auto-unfreeze
```

**权限**: `sys:seeker:status`

**响应**: `Result<Integer>` — 返回解封的账号数量。

---

## 八、求职者监控服务（Seeker Monitor）

**Base URL**: `/api/admin/seeker-monitor`

> 高性能求职者全景监控，功能与求职者管理模块类似，提供独立的 API 入口。

### 8.1 求职者大盘分页检索

```
POST /api/admin/seeker-monitor/list
```

**权限**: `sys:seeker:list`

**请求参数**: `JobSeekerQueryDTO`（同 7.1）

**响应**: `Result<Page<SysUser>>`

---

### 8.2 数字化画像详情

```
GET /api/admin/seeker-monitor/detail/{userId}
```

**权限**: `sys:seeker:list`

**路径参数**: `userId` — 求职者ID

**响应**: `Result<JobSeekerDetailVO>`

---

### 8.3 行为时光轴

```
GET /api/admin/seeker-monitor/timeline/{userId}
```

**权限**: `sys:seeker:behavior`

**路径参数**: `userId` — 求职者ID

**响应**: `Result<List<BehaviorTimelineVO>>`

---

### 8.4 风控状态变更

```
POST /api/admin/seeker-monitor/status
```

**权限**: `sys:seeker:status`

**请求参数** (`SeekerStatusRequest`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| userId | Long | 是 | 目标用户ID |
| action | String | 是 | 操作：freeze / unfreeze / delete |
| reason | String | 否 | 处罚原因 |
| frozenExpire | Date | 否 | 冻结到期时间 |

**响应**: `Result<Void>`

---

## 九、市场监控与风控（Market Monitor）

**Base URL**: `/api/admin/market`

### 9.1 预警大盘实时轮询

```
POST /api/admin/market/alerts
```

**权限**: `sys:market:view`

**请求参数** (`AlertQueryDTO`):

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| pageNum | Integer | 否 | 1 | 页码 |
| pageSize | Integer | 否 | 20 | 每页条数 |
| level | String | 否 | — | 级别：P0(严重) / P1(高) / P2(中) / P3(低) |
| source | String | 否 | — | 来源：RateLimiter / behavior_monitor / system_check / manual_report |
| status | String | 否 | — | 状态：active / acknowledged / resolved |

**响应**: `Result<Page<AlertVO>>`

> 前端每 10 秒轮询一次；首屏无筛选条件的查询结果缓存于 Redis（15秒 TTL）。

---

### 9.2 一键断流封杀（核心高危）

```
POST /api/admin/market/block
```

**权限**: `sys:market:block`（高危）

**请求参数** (`BlockUserDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| userIds | List\<Long\> | 是 | 涉事用户ID列表 |
| ips | List\<String\> | 否 | 涉事IP地址列表 |
| alertIds | List\<Long\> | 否 | 关联预警ID列表（状态闭环） |
| reason | String | 是 | 封杀原因 |

**响应**: `Result<Void>`

**业务流程**（事务原子操作）：
1. **封号**：批量 `UPDATE users SET status = 'frozen'`
2. **踢下线**：将用户 Token 加入 Redis 黑名单强制退出
3. **状态闭环**：关联 alerts 更新为 `resolved`
4. **审计留痕**：写入 `operation_logs`

---

### 9.3 误报解除 / 忽略预警

```
POST /api/admin/market/alert/resolve
```

**权限**: `sys:market:resolve`

**请求参数** (`AlertResolveDTO`):

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| alertId | Long | 是 | 预警ID |
| action | String | 是 | 处理动作：acknowledged / resolved |
| clearSoftBan | Boolean | 否 | 是否清除 Redis 限流软限制 |

**响应**: `Result<Void>`

---

### 9.4 限流注解演示接口

```
POST /api/admin/market/demo/rate-limited
```

**权限**: `sys:market:view`

**限流规则**: `@RateLimit(count=50, time=60)` — 60秒内最多50次请求，超限自动拦截并写入 P0 告警。

**响应**: `Result<String>`

---

## 数据库实体模型速查

| 实体 | 表名 | 核心字段 |
|------|------|----------|
| SysUser | users | user_id, username, password, phone, email, status, role_type, frozen_expire |
| Company | companies | company_id, name, credit_code, industry, auth_status, credit_score |
| Job | jobs | job_id, company_id, title, salary_min, salary_max, status |
| Complaint | complaints | complaint_id, complainant_id, target_type, target_id, status, verdict |
| Alert | alerts | alert_id, level, source, message, status |
| AuditRecord | audit_records | record_id, target_type, target_id, action, reason, auditor_id |
| OperationLog | operation_logs | log_id, operator_id, action, target_type, target_id, details, ip_address |
| UserBehaviorLog | user_behavior_logs | log_id, user_id, action_type, target_type, target_id, duration_seconds |
| HrProfile | hr_profiles | profile_id, user_id, company_id, real_name, position |
| JobSeekerProfile | job_seeker_profiles | profile_id, user_id, real_name, school, education, desired_job_title |
| AbilityRadar | ability_radar | radar_id, user_id, tech_skills, communication, leadership, problem_solving, teamwork |
| Resume | resumes | resume_id, user_id, file_url, parsed_content |
| ResumeParsed | resume_parsed | parsed_id, user_id, structured_data (JSONB) |
| UserNotification | user_notifications | notification_id, user_id, type, content, is_read |

---

## 运行与部署

### 环境要求

- **JDK**: 17+
- **数据库**: PostgreSQL（端口 5432，数据库名 `zhihang`）
- **缓存**: Redis（端口 6379）

### 启动命令

```bash
# 开发环境启动
mvn spring-boot:run

# 打包
mvn clean package -DskipTests

# 运行 Jar
java -jar target/zhihangManager-0.0.1-SNAPSHOT.jar
```

### 配置文件

主配置位于 `src/main/resources/application.yml`，包含数据源、Redis、MyBatis-Plus 及 Knife4j 配置。

### API 文档

启动后访问 Knife4j 文档页面：

```
http://localhost:8080/doc.html
```

OpenAPI 3 规范 JSON：

```
http://localhost:8080/v3/api-docs
```
