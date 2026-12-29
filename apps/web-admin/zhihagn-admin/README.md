# 职航管理系统 (Zhihang Admin)

[![Spring Boot](https://img.shields.io/badge/Spring%20Boot-3.1.5-brightgreen.svg)](https://spring.io/projects/spring-boot)
[![Vue](https://img.shields.io/badge/Vue-3.4.15-green.svg)](https://vuejs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

## 项目概述

职航管理系统是一个**前后端分离**的招聘市场监管与智能管理平台，旨在为高校就业指导中心、教育监管部门提供全方位的招聘服务监管能力。系统实现了从用户管理、招聘市场监管、AI智能体质量调控到内容管理和系统运维的全链路功能。

### 核心特性

- 🔐 **RBAC权限控制** - 基于角色的访问控制 + 动态路由 + 按钮级权限
- 🛡️ **限流保护机制** - 自定义@RateLimit注解 + AOP拦截 + Redis计数
- ⚡ **原子事务操作** - 一键断流封杀（封号+踢下线+状态闭环+审计留痕）
- ⏰ **定时任务调度** - 自动解封到期账号 + 微服务指标采集
- 📊 **人机协同监控** - AI评分 + HR标注 + 偏差率实时监控
- 🔄 **软删除机制** - 逻辑删除 + 数据恢复
- 📝 **行为追踪** - 用户行为日志 + 异常检测 + 时光轴展示

---

## 技术栈

### 后端技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Spring Boot | 3.1.5 | 核心框架 |
| Spring Security | 3.1.5 | 安全认证框架 |
| MyBatis-Plus | 3.5.5 | ORM持久层框架 |
| PostgreSQL | 16 | 关系型数据库 |
| Redis | 7.x | 缓存数据库 |
| JWT (jjwt) | 0.11.5 | Token生成与验证 |
| Knife4j | 4.3.0 | API文档工具（Swagger增强） |
| Lombok | 1.18.30 | Java代码简化工具 |
| HikariCP | 5.0.1 | 数据库连接池 |

### 前端技术栈

| 技术 | 版本 | 说明 |
| :--- | :--- | :--- |
| Vue | 3.4.15 | 渐进式JavaScript框架 |
| Vite | 5.0.11 | 下一代前端构建工具 |
| Element Plus | 2.5.1 | Vue 3组件库 |
| Pinia | 2.1.7 | Vue状态管理 |
| Vue Router | 4.2.5 | Vue路由管理器 |
| Axios | 1.6.5 | HTTP客户端 |
| ECharts | 6.1.0 | 数据可视化图表库 |
| Sortable.js | 1.15.7 | 列表拖拽排序库 |
| @element-plus/icons-vue | 2.3.1 | Element Plus图标库 |

---

## 项目结构

```
zhihagn-admin/
├── zhihangManager/                    # 后端项目（Spring Boot）
│   ├── src/main/java/gzu/org/zhihangmanager/
│   │   ├── ZhihangManagerApplication.java    # 主启动类（启用定时任务和异步支持）
│   │   ├── annotation/                       # 自定义注解
│   │   │   └── RateLimit.java                # 限流注解
│   │   ├── aspect/                           # AOP切面
│   │   ├── common/                           # 通用模块
│   │   │   ├── exception/
│   │   │   │   └── GlobalExceptionHandler.java   # 全局异常处理
│   │   │   ├── utils/
│   │   │   │   ├── JwtUtils.java             # JWT工具类
│   │   │   │   └── TokenBlacklistUtils.java  # Token黑名单工具
│   │   │   └── Result.java                   # 统一返回结果封装
│   │   ├── config/                           # 配置类
│   │   │   ├── MybatisPlusConfig.java        # MyBatis Plus配置
│   │   │   ├── RedisConfig.java              # Redis配置
│   │   │   ├── SwaggerConfig.java            # Swagger文档配置
│   │   │   ├── SecurityConfig.java           # Spring Security配置
│   │   │   ├── WebMvcConfig.java             # Web MVC配置
│   │   │   └── AutoUnfreezeTask.java         # 自动解封定时任务
│   │   ├── controller/                       # 控制器层
│   │   │   ├── auth/                         # 认证相关
│   │   │   │   ├── AuthController.java       # 登录/登出/改密
│   │   │   │   └── dto/
│   │   │   ├── admin/                        # 后台管理相关（核心模块）
│   │   │   │   ├── JobSeekerAdminController.java      # 求职者管理
│   │   │   │   ├── CompanyAdminController.java        # 企业管理
│   │   │   │   ├── CompanyCreditController.java       # 企业信用管理
│   │   │   │   ├── ComplaintArbitrationController.java # 投诉仲裁
│   │   │   │   ├── MarketMonitorController.java       # 市场监控风控
│   │   │   │   ├── SeekerMonitorController.java       # 求职者行为监控
│   │   │   │   ├── JobRegulateController.java         # 岗位监管
│   │   │   │   ├── AIAgentQualityController.java      # AI质量监控
│   │   │   │   ├── ModelControlController.java        # 模型版本控制
│   │   │   │   ├── QuestionBankController.java        # 题库管理
│   │   │   │   ├── ExperienceAuditController.java     # 面经审核
│   │   │   │   ├── NewsPublishController.java         # 资讯发布
│   │   │   │   ├── ResourceManagementController.java  # 资源管理
│   │   │   │   ├── OperationLogController.java        # 操作日志
│   │   │   │   └── OpsAlertController.java            # 运维告警
│   │   │   └── SystemController.java         # 系统菜单路由
│   │   ├── domain/                           # 实体类（23个）
│   │   │   ├── SysUser.java                  # 系统用户
│   │   │   ├── Permission.java               # 权限
│   │   │   ├── JobSeekerProfile.java         # 求职者画像
│   │   │   ├── Company.java                  # 企业信息
│   │   │   ├── HrProfile.java                # HR画像
│   │   │   ├── Resume.java                   # 简历
│   │   │   ├── ResumeParsed.java             # AI解析简历
│   │   │   ├── AbilityRadar.java             # 能力雷达
│   │   │   ├── Job.java                      # 岗位
│   │   │   ├── InterviewSession.java         # 面试会话
│   │   │   ├── Annotation.java               # 标注任务
│   │   │   ├── Complaint.java                # 投诉
│   │   │   ├── AuditRecord.java              # 审核记录
│   │   │   ├── UserBehaviorLog.java          # 用户行为日志
│   │   │   ├── OperationLog.java             # 操作日志
│   │   │   ├── Alert.java                    # 告警
│   │   │   ├── ServiceMetrics.java           # 服务指标
│   │   │   ├── DataBackup.java               # 数据备份
│   │   │   ├── ModelVersion.java             # 模型版本
│   │   │   ├── QuestionBank.java             # 题库
│   │   │   ├── InterviewExperience.java      # 面经
│   │   │   ├── LearningResource.java         # 学习资源
│   │   │   ├── SystemAnnouncement.java       # 系统公告
│   │   │   └── UserNotification.java         # 用户通知
│   │   ├── mapper/                           # Mapper接口（26个）
│   │   ├── service/                          # Service接口（18个）
│   │   ├── service/impl/                     # Service实现类（15个）
│   │   ├── security/                         # 安全模块
│   │   │   └── JwtAuthenticationFilter.java  # JWT认证过滤器
│   │   ├── interceptor/                      # 拦截器
│   │   │   └── RateLimitInterceptor.java     # 限流拦截器
│   │   ├── vo/                               # 视图对象
│   │   │   ├── UserRouterVO.java             # 用户路由VO
│   │   │   └── MenuVO.java                   # 菜单VO
│   │   └── util/                             # 工具类
│   ├── src/main/resources/
│   │   ├── application.yml                   # 主配置文件
│   │   └── mapper/                           # MyBatis XML映射文件
│   └── sql/                                  # 数据库SQL脚本
│       ├── public.sql                        # 主数据库脚本（完整表结构和初始数据）
│       ├── ops_alert_module.sql              # 运维告警模块表结构
│       ├── market_monitor_indexes.sql        # 市场监控索引优化
│       ├── fix_operation_logs_columns.sql    # 修复operation_logs字段
│       └── README.md                         # 数据库更新说明文档
│
├── zhihang-admin/                     # 前端项目（Vue 3）
│   ├── src/
│   │   ├── App.vue                    # 根组件
│   │   ├── main.js                    # 入口文件
│   │   ├── api/                       # API接口层（14个文件）
│   │   │   ├── auth.js                # 认证接口
│   │   │   ├── seeker.js              # 求职者接口
│   │   │   ├── company.js             # 企业接口
│   │   │   ├── complaint.js           # 投诉接口
│   │   │   ├── job.js                 # 岗位接口
│   │   │   ├── monitor.js             # 市场监控接口
│   │   │   ├── aiQuality.js           # AI质量接口
│   │   │   ├── model.js               # 模型接口
│   │   │   ├── experience.js          # 面经接口
│   │   │   ├── news.js                # 资讯接口
│   │   │   ├── resource.js            # 资源接口
│   │   │   ├── question.js            # 题库接口
│   │   │   ├── operationLog.js        # 操作日志接口
│   │   │   └── opsAlert.js            # 运维告警接口
│   │   ├── router/                    # 路由配置
│   │   │   └── index.js               # 路由守卫+动态路由加载
│   │   ├── store/                     # 状态管理
│   │   │   ├── user.js                # 用户状态
│   │   │   └── permission.js          # 权限状态（动态路由生成）
│   │   ├── layout/                    # 布局组件
│   │   │   ├── index.vue              # 主布局（侧边栏+顶栏+内容区）
│   │   │   ├── Sidebar.vue            # 侧边栏菜单
│   │   │   └── SidebarMenuItem.vue    # 菜单项组件
│   │   ├── views/                     # 页面视图（核心功能页面统一归于sys目录下）
│   │   ├── utils/                     # 工具类
│   │   │   └── request.js             # Axios封装
│   │   ├── assets/                    # 静态资源
│   │   └── directives/                # 自定义指令
│   │       └── permission.js          # 按钮级权限控制指令
│   ├── package.json                   # 依赖配置
│   ├── vite.config.js                 # Vite配置
│   └── index.html                     # HTML模板
│
└── test-backend.ps1                   # 后端健康检查脚本
```

---

## 环境要求

### 后端环境

- JDK 17 或更高版本
- Maven 3.6+
- PostgreSQL 16
- Redis 7.x

### 前端环境

- Node.js 18+
- npm 9+ 或 yarn 1.22+

---

## 快速开始

### 1. 数据库初始化

```bash
# 创建数据库（请确保密码和端口与application.yml中的配置一致）
createdb -U postgres zhihang

# 导入初始数据（注：项目中当前未包含现成的sql初始化文件，请根据实体类或备份文件自行创建表结构及初始数据）
# psql -U postgres -d zhihang < 你的sql文件路径 >
```

### 2. 后端启动

```bash
cd zhihangManager

# 修改配置文件 src/main/resources/application.yml
# 确保数据库和Redis连接配置正确

# 使用Maven编译并运行
mvn clean package
java -jar target/zhihang-manager-0.0.1-SNAPSHOT.jar

# 或者开发模式运行
mvn spring-boot:run
```

后端服务将运行在 `http://localhost:8088`

### 3. 前端启动

```bash
cd zhihang-admin

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将运行在 `http://localhost:3000`，代理请求到后端 `http://localhost:8088`

### 4. 访问系统

- 前端界面：http://localhost:3000
- 后端API文档：http://localhost:8088/doc.html
- 默认管理员账号：请联系系统管理员获取

---

## 第六部分：平台管理员PC端后台功能详述

本章节详细描述平台管理员PC端后台的六大核心功能模块，涵盖用户管理、招聘市场监管、AI系统管理、内容管理、系统运维和数据大屏。

---

### 6.1 用户管理模块

用户管理模块是平台的核心基础功能，提供对求职者、企业和HR的全面管理能力。

#### 6.1.1 求职者管理

**功能描述：**
提供对平台注册求职者的全生命周期管理，包括信息查看、状态控制、行为监控等。

**主要功能点：**

1. **分页多条件检索**
   - 支持按姓名、手机号、邮箱、学校、专业、学历、状态等7种筛选条件
   - 支持模糊搜索和精确匹配
   - 支持按注册时间、活跃度排序

2. **全量数字化画像查看**
   - 基本信息：姓名、性别、年龄、联系方式、教育背景
   - 能力雷达：专业技能、沟通能力、学习能力等多维度评估
   - 求职意向：期望职位、期望薪资、工作地点偏好
   - 简历附件：在线预览和下载

3. **账号状态变更**
   - 冻结/解封：手动控制账号可用状态
   - 注销账号：永久删除用户数据（软删除）
   - 状态批量操作：支持批量冻结/解封

4. **动态限时冻结**
   - 支持设置冻结天数（1天、3天、7天、30天、自定义）
   - 自动解封定时任务每天凌晨2点扫描到期冻结账号
   - 冻结原因记录和审计

5. **行为日志时光轴查询**
   - 查看用户所有操作记录（登录、浏览、投递、面试等）
   - 时间轴可视化展示
   - 支持按操作类型筛选

6. **活跃度等级计算**
   - 根据登录频率、投递次数、面试参与度计算活跃度
   - 活跃度等级：S/A/B/C/D五级
   - 活跃度趋势图表

7. **异常行为检测**
   - 频繁切换设备登录
   - 短时间内大量投递简历
   - 异常时间段活跃
   - 虚假简历特征识别

**后端接口：**
- `GET /api/admin/job-seeker/list` - 求职者列表
- `GET /api/admin/job-seeker/{id}` - 求职者详情
- `PUT /api/admin/job-seeker/{id}/status` - 更新状态
- `POST /api/admin/job-seeker/{id}/freeze` - 冻结账号
- `GET /api/admin/job-seeker/{id}/behavior-logs` - 行为日志
- `GET /api/admin/job-seeker/{id}/activity-level` - 活跃度等级

**前端页面：**
- `sys/user/seeker/index.vue` - 求职者列表页（24.8KB，功能完整）

---

#### 6.1.2 企业管理

**功能描述：**
对入驻平台的企业进行全面管理，包括资质审核、信用评级、HR管理等。

**主要功能点：**

1. **企业列表查询**
   - 按企业名称、统一社会信用代码、行业、规模筛选
   - 显示企业认证状态、信用等级、在招职位数
   - 支持批量操作

2. **企业资质审核**
   - 营业执照审核：OCR识别+人工复核
   - 企业认证信息审核
   - 审核记录留痕

3. **企业详情查看**
   - 企业基本信息：名称、Logo、简介、官网
   - 工商信息：统一社会信用代码、注册资本、成立日期
   - 联系信息：地址、电话、邮箱
   - HR团队信息

4. **HR信息管理**
   - HR账号列表：姓名、手机号、职位、权限
   - HR账号状态控制：启用/禁用
   - HR权限分配

5. **企业信用分管理**
   - 信用分查询：初始100分，违规扣分
   - 信用分调整：管理员手动加减分
   - 信用等级排名：AAA/AA/A/B/C/D

**后端接口：**
- `GET /api/admin/company/list` - 企业列表
- `GET /api/admin/company/{id}` - 企业详情
- `PUT /api/admin/company/{id}/audit` - 企业资质审核
- `GET /api/admin/company/{id}/hr-list` - HR列表
- `PUT /api/admin/company/{id}/credit-score` - 调整信用分

**前端页面：**
- `sys/user/company/audit.vue` - 企业审核页（25.5KB，功能完整）
- `sys/user/company/credit.vue` - 企业信用页（12.2KB，功能完整）

---

#### 6.1.3 信用评级体系

**功能描述：**
建立企业和求职者的双向信用评级体系，促进诚信招聘。

**主要功能点：**

1. **企业信用评级**
   - 初始分数：100分
   - 扣分规则：
     - 发布虚假职位：-10分/次
     - 骚扰求职者：-5分/次
     - 泄露用户信息：-20分/次
     - 恶意拖欠薪资：-30分/次
   - 加分规则：
     - 及时响应求职者：+2分/次
     - 面试反馈积极：+1分/次
     - 成功录用且评价良好：+5分/次

2. **信用等级划分**
   - AAA级（95-100分）：优秀企业，优先推荐
   - AA级（85-94分）：良好企业，正常推荐
   - A级（75-84分）：一般企业，限制推荐数量
   - B级（60-74分）：较差企业，需人工审核
   - C级（40-59分）：高风险企业，暂停发布职位
   - D级（0-39分）：失信企业，永久封禁

3. **信用分调整流程**
   - 系统自动调整：基于用户行为和投诉
   - 管理员手动调整：需填写调整原因
   - 调整记录留痕：可查看历史调整记录

4. **信用分预警**
   - 低于80分：黄色预警，提醒关注
   - 低于60分：橙色预警，限制部分功能
   - 低于40分：红色预警，自动封禁

**后端接口：**
- `GET /api/admin/company-credit/list` - 企业信用列表
- `PUT /api/admin/company-credit/{id}/score` - 调整信用分
- `GET /api/admin/company-credit/{id}/history` - 信用分历史

**前端页面：**
- `sys/user/company/credit.vue` - 企业信用管理页

---

### 6.2 招聘市场监管模块

招聘市场监管模块是平台的核心监管功能，实现对招聘全流程的实时监控和风险管控。

#### 6.2.1 岗位审核

**功能描述：**
对企业发布的职位进行审核，防止虚假、违规职位上线。

**主要功能点：**

1. **岗位列表查询**
   - 按职位名称、企业、状态、发布时间筛选
   - 显示职位基本信息、审核状态
   - 支持批量审核

2. **岗位详情查看**
   - 职位描述、职责要求、任职资格
   - 薪资待遇、工作地点、所属部门
   - 历史审核记录

3. **违规岗位下架**
   - 一键下架违规职位
   - 下架原因选择：虚假信息、歧视性要求、违法违规等
   - 下架通知推送给企业HR

4. **岗位审核管理**
   - 待审核列表：新发布职位待审核
   - 审核通过/拒绝：填写审核意见
   - 审核时效：24小时内完成审核

5. **敏感词检测**
   - 职位描述敏感词高亮
   - 歧视性词汇自动识别（性别、地域、民族等）
   - 薪资范围合理性检测

**后端接口：**
- `GET /api/admin/job-regulate/list` - 岗位列表
- `GET /api/admin/job-regulate/{id}` - 岗位详情
- `PUT /api/admin/job-regulate/{id}/audit` - 岗位审核
- `PUT /api/admin/job-regulate/{id}/offline` - 下架职位

**前端页面：**
- `market/job/audit.vue` - 岗位审核页（12.8KB，功能完整）

---

#### 6.2.2 实时预警大盘

**功能描述：**
实时监控平台招聘风险，P0-P3四级预警系统。

**主要功能点：**

1. **预警分级**
   - P0（严重）：需要立即处理的重大风险
     - 批量发布虚假职位
     - 企业涉嫌诈骗
     - 大规模用户投诉
   - P1（重要）：需要尽快处理的风险
     - 单个虚假职位
     - 企业信用分低于警戒线
     - 频繁被投诉
   - P2（一般）：需要关注的风险
     - 职位描述疑似违规
     - 企业长时间未响应
     - 异常投递行为
   - P3（提示）：提示信息
     - 新企业首次发布职位
     - 职位即将过期
     - 常规系统通知

2. **预警大盘实时轮询**
   - 每30秒自动刷新预警数据
   - 各级别预警数量统计
   - 预警趋势图表

3. **预警处理**
   - 一键断流封杀：封号+踢下线+状态闭环+审计留痕
   - 误报解除：标记为误报，不计入考核
   - 忽略预警：暂时忽略，不再提醒

4. **限流保护**
   - 基于@RateLimit注解+AOP拦截
   - IP黑名单管理
   - 高频操作限制

**后端接口：**
- `GET /api/admin/market-monitor/alerts` - 预警列表
- `GET /api/admin/market-monitor/alerts/stats` - 预警统计
- `PUT /api/admin/market-monitor/alerts/{id}/handle` - 处理预警
- `POST /api/admin/market-monitor/alerts/{id}/block` - 一键封杀

**前端页面：**
- `sys/market/monitor.vue` - 市场监控大盘（17.3KB，功能完整）

---

#### 6.2.3 投诉处理

**功能描述：**
处理求职者对企业的投诉，维护平台秩序。

**主要功能点：**

1. **投诉列表查询**
   - 按投诉状态、投诉类型、企业、时间筛选
   - 显示投诉基本信息：投诉人、被投诉企业、投诉内容
   - 支持批量操作

2. **投诉详情查看**
   - 投诉详细信息：投诉内容、证据材料、涉及职位
   - 投诉处理历史记录
   - 相关企业信息和HR信息

3. **仲裁处理**
   - 指派仲裁员：指定专人处理投诉
   - 仲裁结果：支持/驳回/调解
   - 仲裁意见填写
   - 处罚措施：警告、扣分、下架职位、封号

4. **投诉状态管理**
   - 待受理：新提交的投诉
   - 处理中：已指派仲裁员
   - 已解决：仲裁完成
   - 已关闭：投诉撤销或超时

5. **投诉统计分析**
   - 投诉总量统计
   - 投诉类型分布
   - 被投诉企业排行榜
   - 投诉处理时效

**后端接口：**
- `GET /api/admin/complaint-arbitration/list` - 投诉列表
- `GET /api/admin/complaint-arbitration/{id}` - 投诉详情
- `PUT /api/admin/complaint-arbitration/{id}/assign` - 指派仲裁员
- `PUT /api/admin/complaint-arbitration/{id}/arbitrate` - 提交仲裁结果

**前端页面：**
- `market/complaint/index.vue` - 投诉管理页（9.0KB，功能完整）
- `sys/complaint/list/index.vue` - 投诉列表页（9.4KB，功能完整）

---

### 6.3 AI系统管理模块

AI系统管理模块提供对平台AI智能体的全面管控能力，包括模型版本、面试监控、题库管理等。

#### 6.3.1 模型版本控制

**功能描述：**
管理AI模型版本，支持版本切换和性能对比。

**主要功能点：**

1. **模型版本列表**
   - 显示所有模型版本：版本号、发布时间、性能指标
   - 当前使用版本标识
   - 版本状态：使用中/已废弃/测试中

2. **模型版本切换**
   - 一键切换到指定版本
   - 切换前确认提示
   - 切换记录留痕

3. **模型性能对比**
   - 多版本性能指标对比：准确率、响应时间、吞吐量
   - 性能趋势图表
   - A/B测试结果展示

4. **模型回滚**
   - 快速回滚到上一稳定版本
   - 紧急回滚机制

**后端接口：**
- `GET /api/admin/model-control/versions` - 模型版本列表
- `PUT /api/admin/model-control/switch` - 切换模型版本
- `GET /api/admin/model-control/compare` - 性能对比

**前端页面：**
- `ai/model/control.vue` - 模型控制页（11.4KB，功能完整）

---

#### 6.3.2 AI面试监控

**功能描述：**
实时监控AI面试过程，确保面试质量和公平性。

**主要功能点：**

1. **面试会话列表**
   - 正在进行的面试会话
   - 会话状态：进行中/已完成/已中断
   - 面试时间、候选人、面试官信息

2. **人机评分偏差统计**
   - AI评分与HR评分对比
   - 偏差率计算：|AI评分 - HR评分| / HR评分
   - 偏差率阈值预警（超过20%标红）

3. **面试质量指标**
   - 面试完成率
   - 平均面试时长
   - 候选人满意度
   - HR采纳率

4. **异常面试检测**
   - 面试时长异常（过短或过长）
   - 评分异常（过高或过低）
   - 频繁中断面试

**后端接口：**
- `GET /api/admin/ai-quality/interview-sessions` - 面试会话列表
- `GET /api/admin/ai-quality/deviation-stats` - 偏差统计
- `GET /api/admin/ai-quality/quality-metrics` - 质量指标

**前端页面：**
- `sys/ai/interview/monitor.vue` - AI面试监控页

---

#### 6.3.3 标注任务管理

**功能描述：**
指派HR对AI面试结果进行人工标注，用于模型训练和优化。

**主要功能点：**

1. **标注任务列表**
   - 待标注任务：等待HR标注
   - 已标注任务：已完成标注
   - 任务优先级：高/中/低

2. **指派标注任务**
   - 选择待标注的面试会话
   - 指派给指定HR
   - 设置截止时间

3. **标注进度跟踪**
   - 标注完成率
   - HR标注效率统计
   - 标注质量评估

4. **标注结果审核**
   - 审核HR标注结果
   - 标注一致性检查
   - 标注数据纠错

**后端接口：**
- `GET /api/admin/ai-quality/annotation-tasks` - 标注任务列表
- `POST /api/admin/ai-quality/annotation-tasks/assign` - 指派任务
- `GET /api/admin/ai-quality/annotation-tasks/progress` - 标注进度

**前端页面：**
- `sys/ai/annotation/task.vue` - 标注任务页

---

#### 6.3.4 题库管理

**功能描述：**
管理AI面试使用的题目库，支持题目CRUD和分类管理。

**主要功能点：**

1. **题库CRUD**
   - 新增题目：题干、选项、正确答案、难度、分类
   - 编辑题目：修改题目内容
   - 删除题目：软删除，可恢复
   - 批量导入：Excel/CSV格式导入

2. **题目分类管理**
   - 按技能分类：Java、Python、前端、算法等
   - 按题型分类：单选、多选、填空、简答
   - 按难度分类：简单、中等、困难

3. **难度等级设置**
   - 1星（非常简单）
   - 2星（简单）
   - 3星（中等）
   - 4星（困难）
   - 5星（非常困难）

4. **题目使用统计**
   - 题目使用次数
   - 题目正确率
   - 题目区分度
   - 低效题目识别

**后端接口：**
- `GET /api/admin/question-bank/list` - 题目列表
- `POST /api/admin/question-bank` - 新增题目
- `PUT /api/admin/question-bank/{id}` - 更新题目
- `DELETE /api/admin/question-bank/{id}` - 删除题目
- `GET /api/admin/question-bank/categories` - 题目分类

**前端页面：**
- `sys/ai/question/bank.vue` - 题库管理页（13.5KB，功能完整）

---

#### 6.3.5 训练触发

**功能描述：**
触发AI模型重新训练，使用最新标注数据优化模型。

**主要功能点：**

1. **训练任务管理**
   - 查看训练任务列表
   - 训练状态：排队中/训练中/已完成/失败
   - 训练进度实时显示

2. **训练数据准备**
   - 自动收集最新标注数据
   - 数据清洗和预处理
   - 训练集/验证集划分

3. **训练参数配置**
   - 学习率设置
   - 训练轮数（Epochs）
   - 批次大小（Batch Size）

4. **训练结果评估**
   - 训练完成后自动评估
   - 新模型性能指标
   - 与旧模型对比

**后端接口：**
- `POST /api/admin/model-control/train` - 触发训练
- `GET /api/admin/model-control/train/status` - 训练状态
- `GET /api/admin/model-control/train/result` - 训练结果

---

### 6.4 内容管理模块

内容管理模块提供对平台各类内容的审核、发布和管理能力。

#### 6.4.1 面经审核

**功能描述：**
对用户提交的面试经验进行审核，确保内容质量。

**主要功能点：**

1. **面经列表查询**
   - 按状态（待审核/已通过/已拒绝）、企业、职位筛选
   - 显示面经基本信息：标题、作者、提交时间
   - 支持批量操作

2. **面经审核**
   - 审核通过：面经上线展示
   - 审核拒绝：填写拒绝原因
   - 精华标记：高质量面经标记为精华
   - 置顶管理：重要面经置顶展示

3. **下架管理**
   - 下架违规面经
   - 下架原因选择：广告、虚假信息、不当内容等
   - 下架通知推送给作者

4. **面经统计**
   - 面经总量统计
   - 审核通过率
   - 精华面经数量
   - 热门面经排行

**后端接口：**
- `GET /api/admin/experience-audit/list` - 面经列表
- `PUT /api/admin/experience-audit/{id}/approve` - 审核通过
- `PUT /api/admin/experience-audit/{id}/reject` - 审核拒绝
- `PUT /api/admin/experience-audit/{id}/featured` - 标记精华
- `PUT /api/admin/experience-audit/{id}/offline` - 下架

**前端页面：**
- `sys/content/experience/audit.vue` - 面经审核页（18.7KB，功能完整）

---

#### 6.4.2 资讯发布

**功能描述：**
发布和管理平台资讯、公告、政策解读等内容。

**主要功能点：**

1. **资讯CRUD**
   - 新增资讯：标题、内容、封面图、分类
   - 编辑资讯：修改内容
   - 删除资讯：软删除
   - 草稿保存：暂存草稿

2. **资讯发布**
   - 发布资讯：正式上线展示
   - 下架资讯：下线不展示
   - 定时发布：设置发布时间自动发布
   - 批量推送：推送给指定用户群体

3. **资讯分类**
   - 政策资讯：就业政策、法规解读
   - 行业资讯：招聘市场动态、行业报告
   - 平台公告：系统通知、活动信息
   - 求职技巧：简历制作、面试技巧

4. **资讯统计**
   - 阅读量统计
   - 点赞数统计
   - 分享数统计
   - 热门资讯排行

**后端接口：**
- `GET /api/admin/news-publish/list` - 资讯列表
- `POST /api/admin/news-publish` - 新增资讯
- `PUT /api/admin/news-publish/{id}` - 更新资讯
- `DELETE /api/admin/news-publish/{id}` - 删除资讯
- `PUT /api/admin/news-publish/{id}/publish` - 发布资讯
- `PUT /api/admin/news-publish/{id}/schedule` - 定时发布

**前端页面：**
- `sys/content/news/publish.vue` - 资讯发布页（23.5KB，功能完整）

---

#### 6.4.3 资源管理

**功能描述：**
管理学习资源（微课、文档、视频等），支持学生能力提升。

**主要功能点：**

1. **微课资源管理**
   - 资源上传：视频、文档、链接
   - 资源分类：技能类、素质类、政策类
   - 资源标签：便于检索
   - 资源审核：确保内容质量

2. **学习资源CRUD**
   - 新增资源：标题、简介、封面、文件
   - 编辑资源：修改信息
   - 删除资源：软删除
   - 批量操作：批量上架/下架

3. **学生能力弱点分析**
   - 基于简历和面试数据分析
   - 识别学生技能短板
   - 推荐针对性学习资源
   - 学习效果跟踪

4. **微课批量分发**
   - 选择目标学生群体
   - 批量推送学习资源
   - 推送记录留痕
   - 学习进度跟踪

**后端接口：**
- `GET /api/admin/resource-management/list` - 资源列表
- `POST /api/admin/resource-management` - 新增资源
- `PUT /api/admin/resource-management/{id}` - 更新资源
- `DELETE /api/admin/resource-management/{id}` - 删除资源
- `GET /api/admin/resource-management/student-weakness` - 学生弱点分析
- `POST /api/admin/resource-management/batch-distribute` - 批量分发

**前端页面：**
- `sys/content/resource/mgr.vue` - 资源管理页（22.4KB，功能完整）

---

### 6.5 系统运维模块

系统运维模块提供对平台运行状态的全面监控和管理能力。

#### 6.5.1 服务监控

**功能描述：**
实时监控平台各微服务的运行状态和性能指标。

**主要功能点：**

1. **微服务负载监控看板**
   - CPU使用率：实时显示各服务CPU占用
   - 内存使用率：内存占用情况
   - QPS（每秒查询数）：服务吞吐量
   - 响应时间：平均响应时间、P95/P99响应时间
   - 错误率：HTTP 5xx错误比例

2. **服务健康检查**
   - 服务状态：正常/异常/宕机
   - 健康检查接口调用
   - 数据库连接池状态
   - Redis连接状态

3. **性能趋势分析**
   - 24小时性能趋势图
   - 7天性能对比
   - 性能瓶颈识别

4. **服务依赖拓扑**
   - 服务间调用关系
   - 依赖链路追踪
   - 慢调用检测

**后端接口：**
- `GET /api/admin/ops-alert/metrics` - 服务指标
- `GET /api/admin/ops-alert/metrics/stats` - 指标统计
- `GET /api/admin/ops-alert/health` - 健康检查

**前端页面：**
- `sys/ops/health.vue` - 服务健康检查页

---

#### 6.5.2 告警管理

**功能描述：**
管理系统告警，支持分级告警和告警处理。

**主要功能点：**

1. **分级告警**
   - P0（严重）：服务宕机、数据库不可用
   - P1（重要）：性能严重下降、错误率飙升
   - P2（一般）：资源使用率高、响应时间延长
   - P3（提示）：常规警告信息

2. **告警列表查询**
   - 按级别、状态、服务名称筛选
   - 显示告警详情：告警内容、触发时间、持续时间
   - 支持批量操作

3. **告警确认**
   - 确认告警：标记为已读
   - 批量确认：批量标记
   - 告警静音：暂时屏蔽重复告警

4. **告警指派**
   - 指派给指定运维人员
   - 指派通知：短信/邮件/站内信
   - 指派记录留痕

5. **告警解决**
   - 标记告警已解决
   - 填写解决说明
   - 解决方案归档

6. **告警统计**
   - 告警总量统计
   - 各级别告警数量
   - 告警处理时效
   - 告警趋势分析

**后端接口：**
- `GET /api/admin/ops-alert/alerts` - 告警列表
- `GET /api/admin/ops-alert/alerts/stats` - 告警统计
- `PUT /api/admin/ops-alert/alerts/{id}/acknowledge` - 确认告警
- `PUT /api/admin/ops-alert/alerts/{id}/assign` - 指派告警
- `PUT /api/admin/ops-alert/alerts/{id}/resolve` - 解决告警

**前端页面：**
- `sys/ops/alert.vue` - 运维告警页（25.3KB，功能完整）

---

#### 6.5.3 数据备份

**功能描述：**
管理数据库备份和恢复，确保数据安全。

**主要功能点：**

1. **备份策略**
   - 全量备份：完整数据库备份
   - 增量备份：仅备份变化数据
   - 定时备份：每天凌晨3点自动备份
   - 备份保留策略：保留最近30天备份

2. **手动备份**
   - 立即执行备份
   - 备份类型选择：全量/增量
   - 备份说明填写

3. **备份列表**
   - 显示所有备份记录
   - 备份大小、备份时间、备份状态
   - 备份文件下载

4. **数据恢复**
   - 选择备份文件恢复
   - 恢复前确认提示
   - 恢复进度显示
   - 恢复结果通知

5. **备份删除**
   - 删除过期备份
   - 删除指定备份
   - 删除确认提示

6. **备份统计**
   - 备份总量统计
   - 备份文件大小统计
   - 备份成功率
   - 备份趋势图表

**后端接口：**
- `GET /api/admin/ops-alert/backups` - 备份列表
- `POST /api/admin/ops-alert/backups` - 创建备份
- `DELETE /api/admin/ops-alert/backups/{id}` - 删除备份
- `POST /api/admin/ops-alert/backups/{id}/restore` - 恢复备份
- `GET /api/admin/ops-alert/backups/stats` - 备份统计

**前端页面：**
- `sys/ops/components/BackupManagement.vue` - 备份管理组件（17.5KB，功能完整）

---

#### 6.5.4 操作日志

**功能描述：**
记录平台所有操作日志，支持审计溯源。

**主要功能点：**

1. **操作日志查询**
   - 按操作人、操作模块、操作类型、时间筛选
   - 显示日志详情：操作内容、操作时间、IP地址、浏览器信息
   - 支持导出Excel

2. **日志详情查看**
   - 请求参数：完整的请求数据
   - 响应数据：完整的响应数据
   - 操作结果：成功/失败
   - 错误信息：失败时的错误堆栈

3. **操作类型统计**
   - 查询操作次数
   - 新增操作次数
   - 修改操作次数
   - 删除操作次数

4. **模块操作统计**
   - 各模块操作次数排行
   - 高频操作识别
   - 异常操作检测

**后端接口：**
- `GET /api/admin/ops/logs` - 操作日志列表
- `GET /api/admin/ops/logs/{id}` - 日志详情
- `GET /api/admin/ops/logs/export` - 导出Excel
- `GET /api/admin/ops/logs/types` - 操作类型列表
- `GET /api/admin/ops/logs/modules` - 操作模块列表

**前端页面：**
- `sys/ops/audit.vue` - 操作审计页（14.2KB，功能完整）

---

### 6.6 数据大屏模块

数据大屏模块提供可视化的数据展示和监控能力。

#### 6.6.1 运营数据大屏

**功能描述：**
实时展示平台运营数据，包括用户增长、活跃度、交易量等。

**主要功能点：**

1. **用户增长趋势**
   - 日/周/月注册用户数
   - 用户增长曲线
   - 用户来源分析

2. **活跃度统计**
   - DAU（日活跃用户）
   - WAU（周活跃用户）
   - MAU（月活跃用户）
   - 活跃度趋势图

3. **交易数据统计**
   - 职位发布量
   - 简历投递量
   - 面试安排量
   - Offer发放量

4. **内容安全监控**
   - 违规内容拦截数
   - 审核通过率
   - 投诉处理率

**前端页面：**
- `sys/screen/view/index.vue` - 运营数据大屏（✅ 已完成，包含用户增长趋势、活跃度统计、交易数据、内容安全监控等ECharts图表）

---

#### 6.6.2 安全监控大屏

**功能描述：**
实时展示平台安全态势，包括攻击拦截、异常检测等。

**主要功能点：**

1. **攻击拦截统计**
   - SQL注入拦截
   - XSS攻击拦截
   - CSRF攻击拦截
   - DDos攻击拦截

2. **异常流量监控**
   - 异常IP访问
   - 高频请求检测
   - 爬虫行为识别

3. **用户行为异常**
   - 异常登录检测
   - 异常操作检测
   - 数据泄露风险

4. **安全评分**
   - 平台安全评分
   - 安全风险等级
   - 安全建议

**前端页面：**
- `sys/screen/security/index.vue` - 安全监控大屏（✅ 已完成，包含攻击拦截统计、异常流量监控、用户行为异常分析、安全风险等级分布、实时告警列表等）

---

#### 6.6.3 用户分析大屏

**功能描述：**
分析用户行为和特征，提供用户洞察。

**主要功能点：**

1. **用户画像分析**
   - 学历分布
   - 专业分布
   - 地域分布
   - 薪资期望分布

2. **企业分析**
   - 行业分布
   - 规模分布
   - 地域分布
   - 信用分分布

3. **行为分析**
   - 活跃时段分析
   - 功能使用偏好
   - 转化漏斗分析

**前端页面：**
- `sys/screen/analytics/index.vue` - 用户分析大屏（✅ 已完成，包含用户画像分析、企业分析、行为分析、地域分布热力图、转化漏斗等）

---

### 6.7 已完成功能清单

#### ✅ 核心基础功能（100%完成）

- [x] JWT认证授权
- [x] Spring Security集成
- [x] 动态路由加载
- [x] 按钮级权限控制
- [x] Token黑名单机制
- [x] 限流保护（@RateLimit注解+AOP）
- [x] 全局异常处理
- [x] CORS跨域配置
- [x] Swagger/Knife4j API文档
- [x] Redis缓存集成
- [x] MyBatis-Plus ORM
- [x] 定时任务（@EnableScheduling）
- [x] 异步处理（@EnableAsync）
- [x] 操作日志AOP切面

#### ✅ 用户管理模块（100%完成）

- [x] 求职者列表查询（7种筛选条件）
- [x] 求职者详情查看（全量数字化画像）
- [x] 求职者状态变更（冻结/解封/注销）
- [x] 动态限时冻结（支持设置天数）
- [x] 自动解封定时任务
- [x] 行为日志时光轴查询
- [x] 活跃度等级计算
- [x] 异常行为检测
- [x] 企业列表查询
- [x] 企业资质审核
- [x] 企业详情查看
- [x] HR信息管理
- [x] 企业信用分查询
- [x] 企业信用分调整
- [x] 信用等级排名

#### ✅ 招聘市场监管模块（100%完成）

- [x] 岗位列表查询
- [x] 违规岗位下架
- [x] 岗位审核管理
- [x] 预警大盘实时轮询（P0/P1/P2/P3分级）
- [x] 一键断流封杀（封号+踢下线+状态闭环+审计留痕）
- [x] 误报解除/忽略预警
- [x] 限流保护
- [x] IP黑名单管理
- [x] 投诉列表查询
- [x] 投诉详情查看
- [x] 仲裁处理
- [x] 投诉状态管理

#### ✅ AI系统管理模块（100%完成）

- [x] 人机评分偏差统计
- [x] 面试会话列表查询
- [x] 指派标注任务给HR
- [x] 偏差率实时监控
- [x] 模型版本列表
- [x] 模型版本切换
- [x] 模型性能对比
- [x] 题库CRUD
- [x] 题目分类管理
- [x] 难度等级设置

#### ✅ 内容管理模块（100%完成）

- [x] 面经列表查询（按状态/企业/职位筛选）
- [x] 面经审核通过/拒绝
- [x] 精华置顶管理
- [x] 下架管理
- [x] 资讯CRUD
- [x] 资讯发布/下架
- [x] 定时发布
- [x] 批量推送
- [x] 微课资源管理
- [x] 学习资源CRUD
- [x] 学生能力弱点分析
- [x] 微课批量分发

#### ✅ 系统运维模块（100%完成）

- [x] 微服务负载监控看板（CPU/内存/QPS/响应时间/错误率）
- [x] 分级告警管理（P0-P3）
- [x] 告警确认/指派/解决
- [x] 批量处理告警
- [x] 数据灾备管理（备份/恢复/删除）
- [x] 备份统计信息
- [x] 操作日志查询
- [x] 操作日志导出
- [x] 操作类型统计
- [x] 操作模块统计

#### ✅ 数据库设计（100%完成）

- [x] 26张数据表设计
- [x] 主键序列创建
- [x] 外键约束
- [x] 索引优化
- [x] 初始数据填充

#### ✅ 前端页面（95%完成）

- [x] 登录页面
- [x] 系统管理（用户/角色/菜单）
- [x] 求职者管理页面（24.8KB）
- [x] 企业审核页面（25.5KB）
- [x] 企业信用页面（12.2KB）
- [x] 市场监控页面（17.3KB）
- [x] 投诉管理页面（9.0KB + 9.4KB）
- [x] 岗位审核页面（12.8KB）
- [x] 面经审核页面（18.7KB）
- [x] 资讯发布页面（23.5KB）
- [x] 资源管理页面（22.4KB）
- [x] AI质量监控页面（12.7KB）
- [x] 模型控制页面（11.4KB）
- [x] 题库管理页面（13.5KB）
- [x] 运维告警页面（25.3KB）
- [x] 操作审计页面（14.2KB）
- [x] 备份管理组件（17.5KB）
- [x] 多个Drawer详情组件
- [x] **运营数据大屏**（✅ 已完成，包含ECharts图表）
- [x] **安全监控大屏**（✅ 已完成，包含实时告警列表）
- [x] **用户分析大屏**（✅ 已完成，包含地域分布热力图）

#### ✅ 数据大屏模块（100%完成）

所有数据大屏页面已完成开发：

- [x] **运营数据大屏**（`sys/screen/view/index.vue` - ✅ 已完成）
  - 用户增长趋势图（ECharts折线图，支持7天/30天/90天切换）
  - 活跃度统计图（DAU/WAU/MAU对比）
  - 交易数据统计图（职位发布、简历投递、面试安排、Offer发放堆叠柱状图）
  - 内容安全监控面板（违规拦截数、审核通过率、投诉处理率）
  - 学历分布饼图

- [x] **安全监控大屏**（`sys/screen/security/index.vue` - ✅ 已完成）
  - 攻击拦截统计图（SQL注入/XSS/CSRF/DDoS堆叠柱状图）
  - 异常流量监控图（正常流量vs异常流量对比折线图）
  - 用户行为异常分析雷达图（6维度分析）
  - 安全风险等级分布饼图
  - 实时安全告警列表（支持P0-P3分级）

- [x] **用户分析大屏**（`sys/screen/analytics/index.vue` - ✅ 已完成）
  - 用户画像分析：学历分布饼图、专业分布横向柱状图
  - 企业分析：行业分布饼图、规模分布柱状图
  - 行为分析：活跃时段热力图（24小时x7天）、转化漏斗图
  - 地域分布图（中国地图散点图，显示15个主要城市用户分布）

---

### 6.8 未完成功能清单

#### ⚠️ 部分详情页（80%完成）

以下列表页可能需要补充详情抽屉组件：

- [ ] **求职者监控列表详情页**（`sys/seeker/monitor_list/index.vue`）
  - 已有基础列表，可能需要补充详细的行为分析抽屉

- [ ] **求职者预警页面**（`sys/seeker/alerts/index.vue`）
  - 已有基础列表，可能需要补充预警详情和处理抽屉

#### ⚠️ 测试用例（0%完成）

- [ ] **后端单元测试**
  - Controller层测试
  - Service层测试
  - Mapper层测试

- [ ] **后端集成测试**
  - API接口集成测试
  - 数据库操作集成测试

- [ ] **前端单元测试**
  - 组件单元测试
  - API调用测试

- [ ] **端到端测试**
  - 关键业务流程E2E测试

#### ⚠️ API文档完善（90%完成）

- [x] Swagger/Knife4j基础配置已完成
- [x] **Controller接口注释**（✅ 已完成88个@Operation注解）
  - 所有15个Controller都已添加@Tag注解
  - 所有主要接口都已添加@Operation注解，包含详细的summary和description
  - 关键DTO/VO已添加@ApiModel和@ApiModelProperty注解

- [ ] **API示例数据**（可选优化项）
  - 可以提供请求示例
  - 可以提供响应示例

#### ⚠️ 性能优化（部分完成）

- [x] 数据库索引优化已完成（market_monitor_indexes.sql）
- [ ] **Redis缓存策略**
  - 热点数据缓存（用户信息、企业信息）
  - 字典数据缓存（省份、城市、行业）
  - 查询结果缓存（列表查询）

- [ ] **前端性能优化**
  - 路由懒加载（大部分已实现）
  - 组件按需加载
  - 图片懒加载
  - 虚拟滚动（大数据列表）

#### ⚠️ 国际化（0%完成）

- [ ] **前端国际化**
  - i18n配置
  - 中文语言包
  - 英文语言包
  - 组件文本国际化

- [ ] **后端国际化**
  - 消息国际化
  - 异常消息国际化

---

## 七、端口配置

- **后端服务**：`http://localhost:8088`
- **前端服务**：`http://localhost:3000`（代理到后端8088端口）
- **API文档**：`http://localhost:8088/doc.html`

---

## 八、常见问题

### 1. 后端启动失败

**问题：** `Port 8088 is already in use`

**解决：** 修改 `application.yml` 中的 `server.port` 配置，或关闭占用8088端口的进程。

### 2. 前端无法连接后端

**问题：** `Failed to fetch` 或 `Network Error`

**解决：** 
- 检查后端是否正常启动（访问 http://localhost:8088/doc.html）
- 检查 `vite.config.js` 中的代理配置是否正确
- 检查防火墙设置

### 3. 数据库连接失败

**问题：** `Connection refused`

**解决：**
- 检查PostgreSQL是否启动
- 检查 `application.yml` 中的数据库配置（URL、用户名、密码）
- 检查数据库是否已创建

### 4. Redis连接失败

**问题：** `Cannot get Jedis connection`

**解决：**
- 检查Redis是否启动
- 检查 `application.yml` 中的Redis配置

---

## 九、贡献指南

欢迎提交Issue和Pull Request！

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

---

## 十、许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

## 十一、联系方式

如有问题或建议，请通过以下方式联系：

- Issue：[GitHub Issues](https://github.com/your-repo/issues)
- Email：your-email@example.com

---

**最后更新时间：** 2024-05-25
