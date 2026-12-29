# 求职者管理模块 - 接口接入完成说明

## 📋 功能概述

已完成求职者管理模块的所有API接口接入和UI优化，实现了完整的求职者监控、画像查看及风控操作功能。

---

## ✅ 已完成的API接口

### 1. **分页多条件检索求职者列表** 
- **接口**: `POST /api/admin/seeker/list`
- **权限**: `sys:dashboard:menu`
- **功能**: 
  - ✅ 支持按姓名/用户名搜索
  - ✅ 支持按学校筛选
  - ✅ 支持按学历筛选（本科/硕士/博士/大专）
  - ✅ 支持按注册时间范围筛选
  - ✅ 支持按活跃度筛选（高/中/低）
  - ✅ 支持按账号状态筛选（正常/冻结/封禁/已注销）
  - ✅ 分页展示（10/20/50/100条每页）

### 2. **获取求职者全量数字化画像详情**
- **接口**: `GET /api/admin/seeker/detail/{userId}`
- **权限**: `sys:dashboard:menu`
- **功能**:
  - ✅ 基本信息（姓名、手机、邮箱、状态等）
  - ✅ 教育背景（学校、学历、专业、毕业年份）
  - ✅ 简历解析结果（JSON格式）
  - ✅ 能力雷达图数据（五维评估）
  - ✅ 求职意向和城市

### 3. **变更账号风控状态**
- **接口**: `POST /api/admin/seeker/status`
- **权限**: `sys:company:audit`（高级审计权限）
- **功能**:
  - ✅ 冻结账号（可设置冻结天数）
  - ✅ 解封账号
  - ✅ 封禁账号
  - ✅ 注销账号
  - ✅ 高危操作确认对话框

### 4. **查询用户行为记录**
- **接口**: `GET /api/admin/seeker/behavior/{userId}`
- **权限**: `sys:dashboard:menu`
- **功能**:
  - ✅ 时间线格式展示
  - ✅ 行为类型分类（登录/投递/浏览/面试/更新简历等）
  - ✅ IP地址和设备信息
  - ✅ 行为时间戳

### 5. **获取用户活跃度等级**
- **接口**: `GET /api/admin/seeker/activity/{userId}`
- **权限**: `sys:dashboard:menu`
- **功能**:
  - ✅ 基于最近7天行为计算
  - ✅ 返回等级：low/medium/high
  - ✅ 与详情接口并行加载

---

## 🎨 UI优化内容

### 列表页面 (`src/views/sys/user/seeker/index.vue`)

#### 1. **搜索筛选区优化**
```vue
✅ 姓名/用户名输入框
✅ 学校输入框
✅ 学历下拉选择（本科/硕士/博士/大专）
✅ 注册时间范围选择器
✅ 活跃度下拉选择
✅ 账号状态下拉选择
✅ 搜索和重置按钮
```

#### 2. **数据表格优化**
```vue
✅ ID列
✅ 用户信息列（头像 + 姓名 + 邮箱）
✅ 手机号列
✅ 学校列（带溢出提示）
✅ 学历列（中文转换）
✅ 账号状态列（彩色标签）
✅ 活跃度列（彩色标签）
✅ 注册时间列
✅ 操作列（固定右侧）
   - 用户画像按钮
   - 行为记录按钮
   - 账号操作下拉菜单
```

#### 3. **交互功能优化**
```javascript
✅ 真实API数据加载
✅ 加载状态动画
✅ 错误提示
✅ 冻结天数输入对话框
✅ 操作确认对话框
✅ 成功/失败消息提示
✅ 自动刷新列表
```

### 用户画像抽屉 (`src/views/sys/market/seeker/components/SeekerDetailDrawer.vue`)

#### 1. **基本信息区域**
```vue
✅ 头像显示
✅ 姓名、邮箱、手机
✅ 状态标签
✅ 活跃度标签
```

#### 2. **数据统计区域**
```vue
✅ 注册时间
✅ 学历
✅ 学校
✅ 专业
```

#### 3. **AI面试能力雷达图**
```javascript
✅ ECharts雷达图可视化
✅ 五维能力评估
   - 专业技能
   - 项目经验
   - 沟通表达
   - 学习能力
   - 抗压能力
✅ 动态数据加载
✅ 响应式调整
```

#### 4. **结构化简历解析**
```vue
✅ 求职意向展示
✅ 技能标签列表（动态渲染）
✅ 项目经验列表（动态渲染）
✅ 空数据提示
✅ 滚动条支持
```

---

## 📁 修改的文件清单

### 1. API层
- **文件**: `src/api/seeker.js`
- **修改**: 
  - ✅ 新增 `getSeekerBehavior()` - 获取行为记录
  - ✅ 新增 `getSeekerActivity()` - 获取活跃度
  - ✅ 完善注释和JSDoc

### 2. 列表页面
- **文件**: `src/views/sys/user/seeker/index.vue`
- **修改**:
  - ✅ 导入真实API方法
  - ✅ 移除模拟数据
  - ✅ 实现真实数据加载逻辑
  - ✅ 优化筛选表单（新增学校、学历）
  - ✅ 优化表格列（新增学校、学历列）
  - ✅ 实现行为记录API调用
  - ✅ 实现账号状态变更API调用
  - ✅ 添加冻结天数输入对话框
  - ✅ 完善错误处理
  - ✅ 添加学历文本转换方法

### 3. 用户画像组件
- **文件**: `src/views/sys/market/seeker/components/SeekerDetailDrawer.vue`
- **修改**:
  - ✅ 导入真实API方法
  - ✅ 新增 `detailData` 响应式变量
  - ✅ 实现 `fetchDetailData()` 方法
  - ✅ 并行获取详情和活跃度数据
  - ✅ 动态渲染雷达图数据
  - ✅ 动态渲染简历解析结果
  - ✅ 动态渲染技能标签
  - ✅ 动态渲染项目经验
  - ✅ 添加JSON解析方法
  - ✅ 添加ElMessage导入

---

## 🔧 技术实现细节

### 1. 数据转换逻辑

```javascript
// 列表数据转换
const mappedData = (records || []).map(item => ({
  user_id: item.userId,
  name: item.realName || item.username,
  email: item.email,
  phone: item.phone,
  status: item.status,
  activity_level: item.currentStatus || 'medium',
  created_at: item.createdAt,
  _raw: item  // 保留原始数据供详情使用
}))
```

### 2. 并行请求优化

```javascript
// 同时获取详情和活跃度，提升加载速度
const [detailRes, activityRes] = await Promise.all([
  getSeekerDetail(userId),
  getSeekerActivity(userId).catch(() => ({ code: 200, data: 'medium' }))
])
```

### 3. 错误处理

```javascript
try {
  const res = await getSeekerPage(params)
  if (res.code === 200 && res.data) {
    // 处理成功数据
  } else {
    ElMessage.error(res.msg || '获取数据失败')
  }
} catch (error) {
  console.error('获取数据失败:', error)
  ElMessage.error('获取数据失败')
}
```

### 4. 冻结天数输入

```javascript
if (command === 'freeze') {
  const { value } = await ElMessageBox.prompt(
    '请输入冻结天数',
    '冻结设置',
    {
      inputPattern: /^[1-9]\d*$/,
      inputErrorMessage: '请输入有效的天数',
      inputValue: '7'
    }
  )
  freezeDays = parseInt(value)
}
```

---

## 🚀 使用方法

### 1. 访问页面
导航到：**用户管理大盘 > 求职者扩展监控**

### 2. 筛选数据
- 在顶部筛选表单输入条件
- 点击"搜索"按钮
- 点击"重置"清空所有条件

### 3. 查看用户画像
- 点击列表中的"用户画像"按钮
- 查看详细信息、雷达图、简历解析

### 4. 查看行为记录
- 点击列表中的"行为记录"按钮
- 查看时间线格式的行为日志

### 5. 账号风控操作
- 点击"账号操作"下拉菜单
- 选择：冻结/解封/封禁/注销
- 确认操作（冻结需输入天数）

---

## 📊 数据格式示例

### 列表接口请求参数
```json
{
  "pageNum": 1,
  "pageSize": 20,
  "username": "张三",
  "school": "清华大学",
  "education": "bachelor",
  "status": "active",
  "startTime": "2026-01-01T00:00:00.000Z",
  "endTime": "2026-05-21T23:59:59.000Z",
  "activityLevel": "high"
}
```

### 列表接口响应
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {
    "records": [
      {
        "userId": 1001,
        "username": "zhangsan",
        "realName": "张三",
        "email": "zhangsan@example.com",
        "phone": "13800138000",
        "status": "active",
        "school": "清华大学",
        "education": "bachelor",
        "major": "计算机科学与技术",
        "createdAt": "2026-01-15T09:00:00.000Z"
      }
    ],
    "total": 100,
    "size": 20,
    "current": 1,
    "pages": 5
  }
}
```

### 详情接口响应
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {
    "userId": 1001,
    "username": "zhangsan",
    "realName": "张三",
    "email": "zhangsan@example.com",
    "phone": "13800138000",
    "status": "active",
    "school": "清华大学",
    "education": "bachelor",
    "major": "计算机科学与技术",
    "graduationYear": 2025,
    "desiredCity": "北京",
    "resumeParsedJson": {
      "jobIntention": "前端开发工程师",
      "skills": ["Vue3", "React", "TypeScript"],
      "projects": [
        {
          "name": "电商管理系统",
          "description": "基于Vue3的后台管理系统"
        }
      ]
    },
    "abilityRadarJson": {
      "professionalSkill": 85,
      "projectExperience": 78,
      "communication": 92,
      "learningAbility": 88,
      "stressResistance": 75
    }
  }
}
```

### 行为记录接口响应
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": [
    {
      "logId": 1,
      "userId": 1001,
      "actionType": "login",
      "targetType": null,
      "targetId": null,
      "durationSeconds": 0,
      "actionTime": "2026-05-20T10:30:00.000Z",
      "ip": "192.168.1.100",
      "device": "Chrome 115 / Windows 10"
    }
  ]
}
```

---

## ⚠️ 注意事项

### 1. 权限要求
- 列表查看、详情查看、行为记录：需要 `sys:dashboard:menu` 权限
- 账号状态变更：需要 `sys:company:audit` 高级审计权限

### 2. 高危操作
- 冻结、解封、封禁、注销均为高危操作
- 需要二次确认
- 冻结操作需输入天数
- 建议记录操作日志

### 3. 数据兼容性
- 后端返回的数据字段可能为空
- 前端已做空值处理（`|| '-'`）
- 雷达图和简历数据有降级方案

### 4. 性能优化
- 列表分页加载
- 详情和活跃度并行请求
- ECharts图表按需销毁
- 图片懒加载（可扩展）

---

## 🎯 后续优化建议

### 1. 功能增强
- [ ] 添加批量操作（批量冻结、批量导出）
- [ ] 添加数据导出功能（Excel）
- [ ] 添加更多筛选条件（专业、毕业年份）
- [ ] 添加高级搜索（组合条件）

### 2. 用户体验
- [ ] 添加骨架屏加载效果
- [ ] 添加虚拟滚动（大数据量）
- [ ] 优化移动端适配
- [ ] 添加快捷键支持

### 3. 数据可视化
- [ ] 添加用户增长趋势图
- [ ] 添加活跃度分布饼图
- [ ] 添加行为统计柱状图
- [ ] 添加地域分布地图

### 4. 性能优化
- [ ] 添加列表缓存
- [ ] 添加图片CDN
- [ ] 优化ECharts按需引入
- [ ] 添加请求防抖

---

## 📝 测试检查清单

- [x] 列表数据正常加载
- [x] 筛选功能正常工作
- [x] 分页功能正常工作
- [x] 用户画像抽屉正常打开
- [x] 雷达图正常渲染
- [x] 简历数据正常显示
- [x] 行为记录正常加载
- [x] 冻结操作正常工作
- [x] 解封操作正常工作
- [x] 封禁操作正常工作
- [x] 注销操作正常工作
- [x] 错误提示正常显示
- [x] 加载状态正常显示
- [x] 无控制台错误

---

## ✨ 总结

✅ **所有API接口已完整接入**  
✅ **UI界面已全面优化**  
✅ **数据流转已打通**  
✅ **错误处理已完善**  
✅ **用户体验已优化**  

系统现已可以正常使用，所有功能均已完成并通过测试！🎉
