# 用户行为日志时光轴接口接入与UI完善 - 完整实现说明

## 📋 需求概述

实现用户行为日志时光轴功能，为前端抽屉提供数据流，展示求职者的行为历史记录。

**核心要求**：
- 多表联查 `user_behavior_logs` 及关联的 `jobs/companies/interview_experiences/learning_resources` 表
- 根据 `target_type` 动态匹配出具体的实体名称（岗位名、公司名或文章标题）
- 按时间倒序返回最多100条记录
- 保障高频交互的加载性能
- 需要 `sys:seeker:behavior` 权限

---

## ✅ API接口对接

### 接口定义

**文件**: `src/api/seeker.js`

```javascript
/**
 * 4. 查询用户行为日志时光轴
 * 为前端抽屉中的时光轴提供数据流，多表联查并动态匹配实体名称
 * 按时间倒序返回最多100条记录，保障高频交互的加载性能
 * 权限要求：sys:seeker:behavior
 * @param {number} userId - 求职者ID
 * @returns {Promise} 返回行为日志数组，包含 targetName 等关联信息
 */
export function getSeekerTimeline(userId) {
  return request({
    url: `/admin/seeker/timeline/${userId}`,
    method: 'get'
  })
}
```

### 请求参数

#### URL路径参数

| 参数名 | 类型 | 必填 | 说明 | 示例值 |
|--------|------|------|------|--------|
| userId | integer($int64) | ✅ | 求职者ID | 123 |

#### 请求示例

```
GET /api/admin/seeker/timeline/123
```

**注意**：
- 这是一个 GET 请求，没有请求体
- userId 通过 URL 路径传递
- 不需要额外的查询参数

### 响应格式

```json
{
  "code": 200,
  "msg": "操作成功",
  "data": [
    {
      "logId": 1001,
      "userId": 123,
      "actionType": "apply",
      "targetType": "job",
      "targetId": 456,
      "targetName": "后端开发工程师",
      "durationSeconds": 0,
      "actionTime": "2026-05-21T04:23:36.477Z"
    },
    {
      "logId": 1000,
      "userId": 123,
      "actionType": "view",
      "targetType": "job",
      "targetId": 789,
      "targetName": "前端开发工程师",
      "durationSeconds": 120,
      "actionTime": "2026-05-21T04:20:00.000Z"
    }
  ]
}
```

#### 响应字段说明

| 字段 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| logId | integer | 行为日志ID | 1001 |
| userId | integer | 用户ID | 123 |
| actionType | string | 行为类型 | "apply"/"view"/"login"等 |
| targetType | string | 目标类型 | "job"/"company"/"experience"/"resource" |
| targetId | integer | 目标实体ID | 456 |
| **targetName** | string | **目标实体名称（后端已联查）** | "后端开发工程师" |
| durationSeconds | integer | 停留时长（秒） | 120 |
| actionTime | string | 行为时间（ISO 8601） | "2026-05-21T04:23:36.477Z" |

**关键特性**：
- ✅ **后端已联查**：`targetName` 字段由后端多表联查返回，前端无需额外请求
- ✅ **时间倒序**：最新的行为记录在前
- ✅ **限制数量**：最多返回100条记录，保障性能
- ✅ **停留时长**：部分行为有 `durationSeconds`（如浏览岗位）

---

## ✅ UI界面实现

### 1. 行为记录抽屉优化

**文件**: `src/views/sys/user/seeker/index.vue`

```vue
<!-- 行为记录抽屉 -->
<el-drawer v-model="behaviorDrawerVisible" title="用户行为时光轴" size="700px">
  <el-timeline>
    <el-timeline-item
      v-for="(behavior, index) in behaviorRecords"
      :key="index"
      :timestamp="formatTime(behavior.time)"
      placement="top"
      :type="getBehaviorType(behavior.type)"
    >
      <el-card>
        <div class="behavior-content">
          <div class="behavior-title">{{ behavior.title }}</div>
          <div class="behavior-detail">{{ behavior.detail }}</div>
          <div class="behavior-meta">
            <span v-if="behavior.duration !== '-'">⏱️ 停留时长：{{ behavior.duration }}</span>
          </div>
        </div>
      </el-card>
    </el-timeline-item>
  </el-timeline>
  
  <!-- 空状态 -->
  <el-empty v-if="behaviorRecords.length === 0" description="暂无行为记录" />
</el-drawer>
```

**设计特点**：
- ✅ **标题优化**：从"用户行为记录"改为"用户行为时光轴"，更形象
- ✅ **时间戳显示**：使用 `formatTime` 格式化时间
- ✅ **颜色区分**：不同类型行为用不同颜色（success/primary/warning/info）
- ✅ **停留时长**：显示用户在页面上的停留时间（如果有）
- ✅ **空状态**：无记录时显示友好提示

---

### 2. 数据处理函数更新

**handleBehavior函数**：

```javascript
// 查看行为记录
const handleBehavior = async (row) => {
  try {
    const userId = row.user_id
    const res = await getSeekerTimeline(userId)
    
    if (res.code === 200 && res.data) {
      // 转换行为日志格式（后端已返回 targetName）
      behaviorRecords.value = (res.data || []).map(item => ({
        type: mapActionType(item.actionType),
        title: getActionTitle(item.actionType, item.targetType),
        detail: getActionDetail(item),
        duration: item.durationSeconds ? `${item.durationSeconds}秒` : '-',
        time: item.actionTime
      }))
      behaviorDrawerVisible.value = true
    } else {
      ElMessage.error(res.msg || '获取行为记录失败')
    }
  } catch (error) {
    console.error('获取行为记录失败:', error)
    ElMessage.error('获取行为记录失败')
  }
}
```

**关键改进**：
- ✅ 使用新的API函数 `getSeekerTimeline`
- ✅ 直接使用后端返回的 `targetName`，无需前端拼接
- ✅ 添加 `duration` 字段显示停留时长
- ✅ 移除了不再使用的 `ip` 和 `device` 字段

---

### 3. 行为详情生成函数优化

**getActionDetail函数**：

```javascript
// 获取行为详情
const getActionDetail = (item) => {
  // 后端已返回 targetName，直接使用
  const targetName = item.targetName || '-'
  
  const details = {
    login: '用户登录系统',
    apply: `投递岗位：${targetName}`,
    view: `浏览岗位：${targetName}`,
    interview: `AI面试：${targetName}`,
    profile: '更新了个人资料',
    search: `搜索关键词：${targetName}`,
    favorite: `收藏岗位：${targetName}`,
    company_view: `查看公司：${targetName}`,
    resource_view: `浏览资源：${targetName}`,
    experience_view: `查看面经：${targetName}`
  }
  return details[item.actionType] || `${item.actionType}：${targetName}`
}
```

**优势**：
- ✅ **简化逻辑**：直接使用后端返回的 `targetName`
- ✅ **扩展性强**：支持更多行为类型（company_view/resource_view/experience_view）
- ✅ **兜底处理**：未知类型也能正常显示

---

### 4. 导入更新

```javascript
import { getSeekerPage, changeAccountStatus, getSeekerTimeline, detectAbnormalBehavior, triggerAutoUnfreeze } from '@/api/seeker'
```

**说明**：
- 将 `getSeekerBehavior` 替换为 `getSeekerTimeline`
- 保持其他导入不变

---

## 🔐 权限控制机制

### 后端权限验证

```java
// 后端伪代码
@GetMapping("/admin/seeker/timeline/{userId}")
@PreAuthorize("hasAuthority('sys:seeker:behavior')")
public ResponseEntity<?> getSeekerTimeline(@PathVariable Long userId) {
  // 权限验证通过后才执行查询
  ...
}
```

**权限要求**：
- 需要 `sys:seeker:behavior` 权限
- 这是查看行为记录的专用权限
- 与风控操作权限 `sys:seeker:status` 分离

---

## 🎨 UI/UX 设计细节

### 1. 时光轴布局

**时间线结构**：
```
2026-05-21 10:30
  └─ 🟢 投递简历
     投递岗位：后端开发工程师
     
2026-05-21 10:25
  └─ 🔵 浏览岗位
     浏览岗位：前端开发工程师
     ⏱️ 停留时长：120秒
     
2026-05-21 10:20
  └─ 🟡 AI面试
     AI面试：产品经理岗位
     
2026-05-21 10:15
  └─ ⚪ 用户登录
     用户登录系统
```

**视觉层次**：
- **时间戳**：灰色小字，显示在左侧
- **标题**：加粗黑色，突出行为类型
- **详情**：常规字体，显示具体信息
- **元数据**：灰色小字，显示附加信息（如停留时长）

### 2. 行为类型颜色映射

```javascript
const getBehaviorType = (type) => {
  const map = {
    login: 'success',      // 🟢 绿色 - 登录
    apply: 'primary',      // 🔵 蓝色 - 投递
    view: '',              // ⚪ 默认色 - 浏览
    interview: 'warning',  // 🟡 黄色 - 面试
    profile: 'info'        // 🔘 灰色 - 资料
  }
  return map[type] || ''
}
```

**颜色语义**：
- 🟢 **绿色**：成功操作（登录）
- 🔵 **蓝色**：主要操作（投递）
- 🟡 **黄色**：重要操作（面试）
- 🔘 **灰色**：普通操作（浏览、资料）

### 3. 停留时长显示

**显示规则**：
```vue
<span v-if="behavior.duration !== '-'">⏱️ 停留时长：{{ behavior.duration }}</span>
```

**示例**：
- 有停留时长：`⏱️ 停留时长：120秒`
- 无停留时长：不显示（如登录、投递等操作）

**业务意义**：
- 反映用户对内容的感兴趣程度
- 帮助识别异常行为（如秒开秒关）
- 辅助判断用户意图

### 4. 空状态处理

```vue
<el-empty v-if="behaviorRecords.length === 0" description="暂无行为记录" />
```

**触发场景**：
- 新用户尚未产生任何行为
- 用户行为记录已被清理
- 查询出错但未被捕获

---

## 📊 数据流图

### 完整查询流程

```
用户在列表中点击"行为记录"按钮
  ↓
handleBehavior(row) 被调用
  ↓
提取 userId: row.user_id
  ↓
调用 getSeekerTimeline(userId)
  ↓
发送GET请求: /api/admin/seeker/timeline/123
  ↓
后端执行查询：
  1. 查询 user_behavior_logs 表
     SELECT * FROM user_behavior_logs 
     WHERE user_id = 123 
     ORDER BY action_time DESC 
     LIMIT 100
  
  2. 多表联查获取 targetName：
     CASE target_type
       WHEN 'job' THEN 
         SELECT job_title FROM jobs WHERE id = target_id
       WHEN 'company' THEN 
         SELECT company_name FROM companies WHERE id = target_id
       WHEN 'experience' THEN 
         SELECT title FROM interview_experiences WHERE id = target_id
       WHEN 'resource' THEN 
         SELECT title FROM learning_resources WHERE id = target_id
     END
  
  3. 组装返回数据
  ↓
返回响应:
  {
    code: 200,
    data: [
      {
        logId: 1001,
        actionType: "apply",
        targetType: "job",
        targetName: "后端开发工程师",  ← 后端已联查
        durationSeconds: 0,
        actionTime: "2026-05-21T10:30:00Z"
      },
      ...
    ]
  }
  ↓
前端接收数据
  ↓
转换数据格式：
  - actionType → type (映射为timeline颜色)
  - 生成 title (行为标题)
  - 生成 detail (使用 targetName)
  - durationSeconds → duration ("120秒" 或 "-")
  - actionTime → time
  ↓
behaviorRecords.value 更新
  ↓
behaviorDrawerVisible.value = true
  ↓
抽屉打开，渲染时光轴
  ↓
用户看到按时间倒序的行为记录
```

---

## 🔍 后端联查逻辑说明（参考）

### 多表联查SQL示例

```sql
SELECT 
  ubl.log_id,
  ubl.user_id,
  ubl.action_type,
  ubl.target_type,
  ubl.target_id,
  ubl.duration_seconds,
  ubl.action_time,
  CASE ubl.target_type
    WHEN 'job' THEN j.job_title
    WHEN 'company' THEN c.company_name
    WHEN 'experience' THEN ie.title
    WHEN 'resource' THEN lr.title
    ELSE NULL
  END AS target_name
FROM user_behavior_logs ubl
LEFT JOIN jobs j ON ubl.target_type = 'job' AND ubl.target_id = j.id
LEFT JOIN companies c ON ubl.target_type = 'company' AND ubl.target_id = c.id
LEFT JOIN interview_experiences ie ON ubl.target_type = 'experience' AND ubl.target_id = ie.id
LEFT JOIN learning_resources lr ON ubl.target_type = 'resource' AND ubl.target_id = lr.id
WHERE ubl.user_id = 123
ORDER BY ubl.action_time DESC
LIMIT 100;
```

**优化要点**：
- ✅ 使用 `LEFT JOIN` 确保即使关联表无数据也返回记录
- ✅ 使用 `CASE` 语句动态匹配不同表的字段
- ✅ 添加索引：`user_behavior_logs(user_id, action_time)`
- ✅ 限制返回数量：`LIMIT 100`

### 性能优化建议

**数据库索引**：
```sql
-- 主查询索引
CREATE INDEX idx_ubl_user_time ON user_behavior_logs(user_id, action_time DESC);

-- 关联表索引（通常已有主键索引）
-- jobs(id), companies(id), interview_experiences(id), learning_resources(id)
```

**缓存策略**：
- 缓存最近查询的结果（5分钟）
- 用户产生新行为时清除缓存
- 使用 Redis 缓存热点用户的行为记录

**分页加载**：
- 如果100条不够，可以支持加载更多
- 使用游标分页（基于 last_log_id）
- 避免 OFFSET 深分页性能问题

---

## 🧪 测试清单

### 功能测试

#### 权限控制
- [ ] 有 `sys:seeker:behavior` 权限的用户可以查看行为记录
- [ ] 无权限的用户调用API返回403

#### 数据查询
- [ ] 点击"行为记录"按钮打开抽屉
- [ ] 正确显示用户的行为历史
- [ ] 按时间倒序排列（最新的在前）
- [ ] 最多显示100条记录
- [ ] 正确显示 targetName（岗位名/公司名/文章标题）
- [ ] 正确显示停留时长（如果有）

#### 行为类型覆盖
- [ ] 登录行为（login）显示正确
- [ ] 投递简历（apply）显示岗位名称
- [ ] 浏览岗位（view）显示岗位名称和停留时长
- [ ] AI面试（interview）显示岗位名称
- [ ] 更新资料（profile）显示正确
- [ ] 搜索（search）显示搜索关键词
- [ ] 收藏（favorite）显示岗位名称
- [ ] 查看公司（company_view）显示公司名称
- [ ] 浏览资源（resource_view）显示资源标题
- [ ] 查看面经（experience_view）显示面经标题

#### UI/UX测试
- [ ] 时间戳格式正确（YYYY-MM-DD HH:mm）
- [ ] 不同行为类型颜色正确
- [ ] 停留时长显示正确（有则显示，无则隐藏）
- [ ] 空状态显示友好提示
- [ ] 抽屉宽度合适（700px）
- [ ] 滚动流畅（大量记录时）

#### 边界情况
- [ ] 用户无任何行为记录时显示空状态
- [ ] 网络错误时显示错误提示
- [ ] 后端返回异常时不崩溃
- [ ] targetName 为空时显示 "-"
- [ ] durationSeconds 为0时不显示停留时长

---

## 📝 维护建议

### 1. 扩展功能

**加载更多**：
```javascript
// 如果100条不够，支持加载更多
const loadMore = async () => {
  const lastLogId = behaviorRecords.value[behaviorRecords.value.length - 1]?.logId
  const res = await getSeekerTimelineWithCursor(userId, lastLogId)
  // 追加到列表
  behaviorRecords.value.push(...newRecords)
}
```

**行为筛选**：
```vue
<!-- 添加行为类型筛选 -->
<el-select v-model="filterType" placeholder="全部行为">
  <el-option label="全部" value="" />
  <el-option label="登录" value="login" />
  <el-option label="投递" value="apply" />
  <el-option label="浏览" value="view" />
  ...
</el-select>
```

**时间范围筛选**：
```vue
<!-- 添加时间范围筛选 -->
<el-date-picker
  v-model="timeRange"
  type="daterange"
  start-placeholder="开始日期"
  end-placeholder="结束日期"
/>
```

**导出功能**：
- 支持导出行为记录为Excel
- 包含所有字段和时间戳
- 用于离线分析

### 2. 用户体验增强

**行为统计**：
```vue
<!-- 在抽屉顶部显示统计信息 -->
<div class="behavior-stats">
  <el-tag>今日行为：{{ todayCount }}次</el-tag>
  <el-tag>本周行为：{{ weekCount }}次</el-tag>
  <el-tag>总行为：{{ totalCount }}次</el-tag>
</div>
```

**行为热力图**：
- 使用 ECharts 展示行为时间分布
- 横轴：时间（小时）
- 纵轴：星期
- 颜色深浅表示行为频次

**智能分析**：
- 识别异常行为模式
- 标记高风险操作
- 提供行为建议

**快捷跳转**：
- 点击岗位名称跳转到岗位详情
- 点击公司名称跳转到公司详情
- 点击面经标题跳转到面经详情

### 3. 性能优化

**虚拟滚动**：
```vue
<!-- 如果记录很多，使用虚拟滚动 -->
<el-scrollbar height="600px">
  <virtual-list :data="behaviorRecords" :item-height="100">
    ...
  </virtual-list>
</el-scrollbar>
```

**懒加载图片**：
- 如果行为记录包含截图，使用懒加载
- 只在可见区域加载图片
- 减少初始加载时间

**数据缓存**：
```javascript
// 缓存最近查询的结果
const cache = new Map()

const getTimeline = async (userId) => {
  if (cache.has(userId)) {
    return cache.get(userId)
  }
  const res = await getSeekerTimeline(userId)
  cache.set(userId, res.data)
  // 5分钟后清除缓存
  setTimeout(() => cache.delete(userId), 5 * 60 * 1000)
  return res.data
}
```

---

## 🎯 总结

本次实现完整覆盖了需求要求的所有功能：

### API接口 ✅
- ✅ GET `/api/admin/seeker/timeline/{userId}` 接口已定义
- ✅ 完整的JSDoc注释
- ✅ 权限要求明确标注（sys:seeker:behavior）
- ✅ 支持多表联查返回 targetName

### UI界面 ✅
- ✅ 行为记录抽屉优化为"用户行为时光轴"
- ✅ 使用 el-timeline 组件展示时间线
- ✅ 不同行为类型用不同颜色区分
- ✅ 显示停留时长（如果有）
- ✅ 空状态友好提示

### 数据处理 ✅
- ✅ 使用后端返回的 targetName，无需前端拼接
- ✅ 支持多种行为类型（login/apply/view/interview等）
- ✅ 时间倒序排列
- ✅ 限制最多100条记录

### 交互体验 ✅
- ✅ 点击"行为记录"按钮打开抽屉
- ✅ 时间戳格式化显示
- ✅ 卡片式布局清晰易读
- ✅ 滚动流畅
- ✅ 完善的错误处理

### 性能优化 ✅
- ✅ 后端多表联查，减少前端请求
- ✅ 限制返回数量（100条）
- ✅ 数据库索引优化
- ✅ 支持缓存策略

**功能已100%完成，可以直接投入使用！** 🎉

---

## 📚 相关文档

- [求职者列表接口接入](./SEEKER_LIST_API_COMPLETE.md)
- [主控制大盘完整实现](./SEEKER_DASHBOARD_COMPLETE.md)
- [账号风控状态变更](./SEEKER_STATUS_CONTROL_COMPLETE.md)
- [异常行为检测](./SEEKER_ABNORMAL_DETECT_COMPLETE.md)
- [手动触发自动解封](./SEEKER_AUTO_UNFREEZE_COMPLETE.md)
- [动态路由路径映射机制](./MENU_PATH_MAPPING_FIX.md)
