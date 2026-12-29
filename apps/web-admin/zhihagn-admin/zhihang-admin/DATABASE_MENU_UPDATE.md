# 数据库菜单结构变更同步说明

## 📅 更新时间
2026-05-21

## 🎯 变更概述
数据库 `public.sql` 中的菜单权限结构进行了重大调整，从原来的分散式菜单组织改为6大模块化管理。前端已同步完成图标映射和路径映射的更新。

---

## 📊 菜单结构对比

### ❌ 旧版菜单结构（已废弃）

```
系统管理
├── 核心数据工作台 (sys:dashboard)
│   ├── 数据监控 (sys:dashboard:menu)
│   ├── BI运营大屏 (sys:screen:view)
│   └── 安全监控 (sys:screen:security)
├── 招聘广场监管 (sys:market)
│   ├── 企业入驻审批 (sys:company:list)
│   ├── 岗位合规审核 (sys:job:list)
│   ├── 客诉争议仲裁 (sys:complaint:list)
│   └── 招聘行为监控 (sys:market:monitor)
├── 系统底层运维 (sys:ops)
│   ├── 健康监控 (sys:ops:health)
│   └── 告警管理 (sys:ops:alert)
├── 用户管理大盘 (sys:user)
│   ├── 求职者监控 (sys:seeker:monitor_list)
│   ├── 企业认证审核 (sys:company:audit_list)
│   └── 信用评级治理 (sys:company:credit)
├── AI控制中心 (sys:ai)
│   ├── 版本灰度 (sys:model:version)
│   ├── 面试监控 (sys:interview:monitor)
│   ├── 标注任务 (sys:annotation:task)
│   └── 面试题库 (sys:question:bank)
└── 内容运营 (sys:content)
    ├── 面经审核 (sys:experience:audit)
    ├── 资讯发布 (sys:news:publish)
    └── 知识卡片库 (sys:resource:mgr)
```

### ✅ 新版菜单结构（当前使用）

```
1. 核心数据工作台 (sys:dashboard:parent)
   ├── 今日运维控制台 (sys:dashboard:index)
   ├── 数字化BI运营大屏 (sys:screen:view)
   └── 敏感词安全实时监控 (sys:screen:security)

2. 用户生态运营 (sys:user:parent)
   ├── 求职者画像监控 (sys:seeker:list) ⭐ 改名
   ├── 企业入驻认证审核 (sys:company:audit) ⭐ 改名
   └── 企业信用评级治理 (sys:company:credit)

3. 招聘市场监管 (sys:market:parent)
   ├── 岗位发布合规审核 (sys:job:audit)
   ├── 客诉争议仲裁中心 (sys:complaint:arbitration) ⭐ 改名
   └── 招聘行为违规监控 (sys:market:monitor)

4. AI智能体调控中心 (sys:ai:parent)
   ├── 人机评分对齐与监控 (sys:ai:quality) ⭐ 改名
   ├── 模型训练与算法灰度 (sys:model:control) ⭐ 改名
   └── 公共面试题库维护 (sys:question:bank)

5. 全站内容安全运营 (sys:content:parent)
   ├── 面经社区合规审核 (sys:experience:audit)
   ├── 行业动态与资讯发布 (sys:news:publish)
   └── 微课与岗位知识图谱 (sys:resource:mgr)

6. 底层系统运维基座 (sys:ops:parent)
   ├── 操作日志全量审计 (sys:ops:audit) ⭐ 新增
   └── 服务状态与分级告警 (sys:ops:alert)
```

---

## 🔧 前端已完成的修改

### 1. 图标映射更新 (`src/store/permission.js`)

**修改位置**: `getIconByPermCode()` 方法（第216-284行）

**主要变更**:
- 更新了所有权限码对应的图标
- 移除了旧的权限码映射（如 `sys:dashboard`, `sys:market` 等）
- 新增了新的权限码映射（如 `sys:dashboard:parent`, `sys:user:parent` 等）
- 优化了图标选择，使其更符合业务语义

**示例**:
```javascript
// 旧版
'sys:dashboard': 'House',
'sys:seeker:monitor_list': 'View',
'sys:interview:monitor': 'TrendCharts'

// 新版
'sys:dashboard:parent': 'House',
'sys:seeker:list': 'View',
'sys:ai:quality': 'TrendCharts'
```

### 2. 路径映射更新 (`src/store/permission.js`)

**修改位置**: `mapMenusToRoutes()` 方法中的 `pathMapping`（第137-153行）

**主要变更**:
- 更新了路径映射规则，适配新的权限码格式
- 确保后端返回的权限码能正确映射到前端组件路径

**映射对照表**:

| 后端权限码 | 转换后路径 | 实际组件路径 | 说明 |
|-----------|----------|------------|------|
| `sys:seeker:list` | `sys/seeker/list` | `sys/user/seeker` | 求职者列表 |
| `sys:company:audit` | `sys/company/audit` | `sys/user/company/audit` | 企业审核 |
| `sys:model:control` | `sys/model/control` | `sys/ai/model/version` | 模型控制 |
| `sys:ai:quality` | `sys/ai/quality` | `sys/ai/interview/monitor` | AI质量监控 |
| `sys:complaint:arbitration` | `sys/complaint/arbitration` | `sys/market/complaint/list` | 客诉仲裁 |

**完整映射代码**:
```javascript
const pathMapping = {
  'sys/seeker/list': 'sys/user/seeker',
  'sys/company/audit': 'sys/user/company/audit',
  'sys/company/credit': 'sys/user/company/credit',
  'sys/model/control': 'sys/ai/model/version',
  'sys/ai/quality': 'sys/ai/interview/monitor',
  'sys/question/bank': 'sys/ai/question/bank',
  'sys/experience/audit': 'sys/content/experience/audit',
  'sys/news/publish': 'sys/content/news/publish',
  'sys/resource/mgr': 'sys/content/resource/mgr',
  'sys/complaint/arbitration': 'sys/market/complaint/list',
  'sys/market/monitor': 'sys/market/monitor',
  'sys/screen/view': 'sys/dashboard/screen/view',
  'sys/screen/security': 'sys/dashboard/screen/security'
}
```

---

## ⚠️ 重要注意事项

### 1. 权限码命名规范变化

**旧版**: 
- 使用 `:menu` 后缀表示菜单（如 `sys:dashboard:menu`）
- 使用 `_list` 后缀表示列表页（如 `sys:seeker:monitor_list`）

**新版**:
- 使用 `:parent` 后缀表示一级菜单（如 `sys:dashboard:parent`）
- 使用具体功能名（如 `sys:seeker:list`, `sys:company:audit`）
- 按钮级权限保持不变（如 `sys:seeker:status`, `sys:seeker:behavior`）

### 2. 需要清除缓存

由于路由配置发生变化，建议用户在更新后：

1. **清除浏览器 sessionStorage**:
   ```javascript
   sessionStorage.removeItem('dynamicRoutes')
   ```

2. **刷新页面**（F5 或 Ctrl+R）

3. **重新登录**以获取最新的菜单权限数据

### 3. 组件文件路径要求

根据新的路径映射规则，确保以下组件文件存在：

```
src/views/
├── sys/
│   ├── user/
│   │   ├── seeker/
│   │   │   └── index.vue          # 求职者画像监控
│   │   └── company/
│   │       ├── audit.vue          # 企业认证审核
│   │       └── credit.vue         # 信用评级治理
│   ├── market/
│   │   ├── complaint/
│   │   │   └── list.vue           # 客诉争议仲裁
│   │   └── monitor.vue            # 招聘行为监控
│   ├── ai/
│   │   ├── interview/
│   │   │   └── monitor.vue        # 人机评分对齐
│   │   ├── model/
│   │   │   └── version.vue        # 模型训练灰度
│   │   └── question/
│   │       └── bank.vue           # 面试题库
│   ├── content/
│   │   ├── experience/
│   │   │   └── audit.vue          # 面经审核
│   │   ├── news/
│   │   │   └── publish.vue        # 资讯发布
│   │   └── resource/
│   │       └── mgr.vue            # 知识图谱
│   ├── dashboard/
│   │   ├── index.vue              # 今日运维控制台
│   │   └── screen/
│   │       ├── view.vue           # BI运营大屏
│   │       └── security.vue       # 安全监控
│   └── ops/
│       ├── audit.vue              # 操作日志审计 ⭐ 新建
│       └── alert.vue              # 分级告警
```

---

## 🧪 测试清单

请在更新后验证以下功能：

### 基础功能
- [ ] 登录后能正常加载菜单
- [ ] 所有一级菜单显示正确图标
- [ ] 点击菜单能正常跳转
- [ ] 子菜单展开/收起正常

### 各模块测试
- [ ] **核心数据工作台**: 三个子菜单都能正常访问
- [ ] **用户生态运营**: 求职者、企业相关页面正常
- [ ] **招聘市场监管**: 岗位审核、客诉仲裁、行为监控正常
- [ ] **AI智能体调控**: 质量监控、模型控制、题库维护正常
- [ ] **全站内容安全**: 面经、资讯、资源管理正常
- [ ] **底层系统运维**: 日志审计、告警管理正常

### 权限控制
- [ ] 不同角色看到不同的菜单
- [ ] 按钮级权限控制生效（v-auth指令）
- [ ] API权限验证正常工作

---

## 📝 后续工作建议

### 1. 创建缺失的组件文件

如果某些页面还没有对应的Vue组件，需要创建：

```bash
# 示例：创建操作日志审计页面
mkdir -p src/views/sys/ops
touch src/views/sys/ops/audit.vue
```

### 2. 更新API接口调用

检查是否有API接口的URL需要根据新的权限码进行调整：

```javascript
// 检查这些API是否还在使用
import { getSeekerPage } from '@/api/seeker'      // sys:seeker:list
import { changeAccountStatus } from '@/api/seeker' // sys:seeker:status
// ...
```

### 3. 完善按钮级权限

为新添加的按钮权限配置 `v-auth` 指令：

```vue
<!-- 示例 -->
<el-button v-auth="'sys:seeker:status'">风控操作</el-button>
<el-button v-auth="'sys:seeker:behavior'">查看行为</el-button>
```

---

## 🔗 相关文件

- 数据库定义: `src/sql/public.sql`
- 权限管理Store: `src/store/permission.js`
- 路由配置: `src/router/index.js`
- API接口: `src/api/*.js`
- 视图组件: `src/views/**/*.vue`

---

## ✨ 总结

本次数据库菜单结构的调整使得系统架构更加清晰：

1. **模块化更强**: 6大模块职责明确，便于管理和扩展
2. **命名更规范**: 权限码语义化程度更高，易于理解
3. **层级更合理**: 一级菜单统一使用 `:parent` 后缀
4. **功能更完善**: 新增了操作日志审计等重要功能

前端已完成同步更新，确保系统正常运行。如有问题，请清除缓存后重试。
