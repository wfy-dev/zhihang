# 客诉仲裁管理模块 - 接口对接说明

## 📋 模块概述

客诉仲裁管理模块提供了完整的客诉工单查询、详情查看与仲裁下发功能，包含多维检索、证据链展示、仲裁裁决等核心能力。

## 🎯 功能清单

### 1. 客诉工单列表查询
- ✅ 多条件筛选（状态、对象类型、时间范围）
- ✅ 状态页签切换（待处理/处理中/已裁决/已驳回）
- ✅ 分页查询
- ✅ 举报人姓名脱敏显示
- ✅ 被举报对象类型标签

### 2. 客诉详情查看
- ✅ 完整投诉信息展示
- ✅ 证据链可视化画廊（支持图片预览）
- ✅ 被投诉对象实时状态（企业信用分、岗位状态）
- ✅ 跨表数据聚合（一次请求获取所有关联数据）

### 3. 仲裁裁决下发
- ✅ 裁决结论填写（表单验证）
- ✅ 强制下架岗位开关
- ✅ 信用分扣减配置
- ✅ 二次确认高危操作
- ✅ 审计留痕与双向通知

## 🔌 API 接口对接

### 接口 1: 客诉工单分页大盘接口

**接口地址**: `POST /api/admin/complaint/list`

**功能说明**: 为前端提供多条件筛选的客诉列表。根据状态、时间、对象类型分页查询 complaints 表，LEFT JOIN users 表获取举报人名称，以及目标企业/岗位的名称。排序按 created_at 倒序，优先处理最新工单。

**请求参数**:
```json
{
  "pageNum": 1,
  "pageSize": 10,
  "status": "pending",
  "targetType": "job",
  "startTime": "2026-05-01 00:00:00",
  "endTime": "2026-05-31 23:59:59"
}
```

**参数说明**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| pageNum | integer | 是 | 页码，从 1 开始 |
| pageSize | integer | 是 | 每页条数 |
| status | string | 否 | 工单状态：pending/processing/resolved/rejected |
| targetType | string | 否 | 投诉对象类型：company/job/seeker |
| startTime | string | 否 | 开始时间（YYYY-MM-DD HH:mm:ss） |
| endTime | string | 否 | 结束时间（YYYY-MM-DD HH:mm:ss） |

**响应数据**:
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {
    "records": [
      {
        "complaintId": 789,
        "complainantId": 123,
        "complainantName": "张三",
        "targetType": "job",
        "targetId": 456,
        "targetName": "高薪招聘Java开发",
        "reason": "该岗位存在虚假宣传行为...",
        "status": "pending",
        "createdAt": "2026-05-21T12:05:52.342Z"
      }
    ],
    "total": 100,
    "size": 10,
    "current": 1,
    "pages": 10
  }
}
```

**前端调用示例**:
```javascript
import { getComplaintList } from '@/api/complaint';

const fetchData = async () => {
  const params = {
    pageNum: 1,
    pageSize: 20,
    status: 'pending',
    targetType: 'job',
    startTime: '2026-05-01 00:00:00',
    endTime: '2026-05-31 23:59:59'
  };
  
  const res = await getComplaintList(params);
  tableData.value = res.records;
  pagination.total = res.total;
};
```

---

### 接口 2: 客诉证据链与对象详情获取接口

**接口地址**: `GET /api/admin/complaint/detail/{complaintId}`

**功能说明**: 前端点击【审阅】拉出抽屉时调用，获取全量证据与涉事企业/岗位现状。不仅返回客诉表里的 evidence(JSONB)，还跨表查询涉事 job 的实时状态和 company 的实时信用分。打包返回，避免前端发 3 次请求。

**路径参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| complaintId | integer | 是 | 客诉ID |

**响应数据**:
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {
    "complaintId": 789,
    "complainantId": 123,
    "complainantName": "张三",
    "targetType": "job",
    "targetId": 456,
    "targetName": "高薪招聘Java开发",
    "reason": "该岗位存在虚假宣传行为...",
    "evidence": {
      "images": [
        "https://example.com/evidence1.jpg",
        "https://example.com/evidence2.jpg"
      ],
      "description": "聊天记录截图、岗位描述对比..."
    },
    "status": "pending",
    "verdict": null,
    "companyName": "某某科技有限公司",
    "companyCreditScore": 85,
    "jobTitle": "高薪招聘Java开发",
    "jobStatus": "active"
  }
}
```

**字段说明**:
| 字段名 | 类型 | 说明 |
|--------|------|------|
| complaintId | integer | 客诉单号 |
| complainantId | integer | 举报人ID |
| complainantName | string | 举报人姓名 |
| targetType | string | 投诉对象类型（company/job/seeker） |
| targetId | integer | 投诉对象ID |
| targetName | string | 投诉对象名称 |
| reason | string | 投诉原因概要 |
| evidence | object | 证据材料（JSONB格式，支持图片数组、文本描述等） |
| status | string | 工单状态 |
| verdict | string | 裁决结论（已处理时才有值） |
| companyName | string | 关联企业名称 |
| companyCreditScore | integer | 企业当前信用分 |
| jobTitle | string | 关联岗位名称 |
| jobStatus | string | 岗位当前状态（active/rejected） |

**前端调用示例**:
```javascript
import { getComplaintDetail } from '@/api/complaint';

const fetchComplaintDetail = async (complaintId) => {
  const res = await getComplaintDetail(complaintId);
  complaintDetail.value = res;
  
  // 解析证据列表
  const evidence = res.evidence;
  if (evidence && Array.isArray(evidence.images)) {
    evidenceList.value = evidence.images;
  }
};
```

---

### 接口 3: 一键下发仲裁与多维惩戒接口（核心高危）

**接口地址**: `POST /api/admin/complaint/arbitrate`

**功能说明**: 处理前端提交的仲裁书与惩戒措施。

**执行步骤**:
1. 更新 complaints 表状态为 resolved，写入 verdict 和 processed_by
2. 风控断路器 - 如果勾选下架则 `UPDATE jobs SET status='rejected'`
3. 风控惩戒 - 扣除企业信用分
4. 审计留痕 - 写入 operation_logs(JSONB格式)
5. 双向信令通知 - 向 user_notifications 插入两条站内信（求职者和HR）

**请求参数**:
```json
{
  "complaintId": 789,
  "verdict": "经调查，该岗位存在虚假宣传行为，判定投诉成立。",
  "shouldBanJob": true,
  "deductScore": 15
}
```

**参数说明**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| complaintId | integer | 是 | 客诉ID |
| verdict | string | 是 | 裁决结论文本（将作为官方仲裁结果记录并通知双方） |
| shouldBanJob | boolean | 否 | 是否强制下架关联岗位 |
| deductScore | integer | 否 | 扣减企业信用分数值（建议 5-30 分） |

**响应数据**:
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {}
}
```

**前端调用示例**:
```javascript
import { submitArbitration } from '@/api/complaint';
import { ElMessageBox, ElMessage } from 'element-plus';

const submitArbitration = async () => {
  // 表单验证
  await formRef.value.validate();
  
  // 二次确认
  await ElMessageBox.confirm(
    '确认要下发仲裁书吗？此操作不可撤销！',
    '高危操作确认',
    {
      confirmButtonText: '确定下发',
      cancelButtonText: '取消',
      type: 'warning',
      confirmButtonClass: 'el-button--danger'
    }
  );
  
  const data = {
    complaintId: props.complaintId,
    verdict: arbitrationForm.verdict,
    shouldBanJob: arbitrationForm.shouldBanJob,
    deductScore: arbitrationForm.deductScore
  };
  
  await submitArbitration(data);
  
  ElMessage.success('仲裁书下发成功');
  emit('refresh'); // 刷新列表
};
```

---

## 📁 文件结构

```
src/
├── api/
│   └── complaint.js                      # 客诉相关API接口
├── views/
│   ├── market/
│   │   └── complaint/
│   │       ├── index.vue                 # 客诉仲裁管理主页面
│   │       └── components/
│   │           └── ComplaintArbitrationDrawer.vue  # 仲裁审阅抽屉组件
│   └── sys/
│       └── complaint/
│           └── list/
│               └── index.vue             # 系统管理-客诉列表（复用market组件）
```

## 🎨 UI 界面特性

### 1. 列表页面特性
- **状态页签**: 带徽标的动态计数（待处理数量实时显示）
- **多维筛选**: 投诉对象类型 + 时间范围组合筛选
- **数据脱敏**: 举报人姓名自动脱敏（张三 → 张*）
- **类型标签**: 被举报对象使用不同颜色标签区分
- **分页控件**: 支持 10/20/50/100 条每页切换

### 2. 仲裁抽屉特性
- **投诉详情卡片**: 描述列表展示核心信息
- **证据画廊**: 网格布局展示证据图片，支持点击预览
- **对象状态**: 实时显示企业信用分和岗位状态
- **表单验证**: 裁决结论必填且至少5个字符
- **高危提示**: 红色标签警示仲裁操作不可撤销
- **惩戒配置**: 可视化开关和数字输入器

### 3. 交互体验
- **加载状态**: 表格和抽屉都有 loading 效果
- **错误处理**: 统一的错误提示和日志记录
- **二次确认**: 仲裁下发前弹窗确认
- **自动刷新**: 操作成功后自动刷新列表
- **抽屉关闭**: 自动重置表单状态

## 🔐 权限控制

所有仲裁相关操作都挂载了权限指令：
```vue
<el-button v-auth="'sys:complaint:verdict'">审阅与裁决</el-button>
```

需要在后端权限系统中配置 `sys:complaint:verdict` 权限点。

## 📊 状态流转

```
pending (待处理)
   ↓
processing (处理中) [可选]
   ↓
resolved (已裁决) - 仲裁成功
   或
rejected (已驳回) - 仲裁驳回
```

## 🎯 使用场景

### 场景 1: 查看待处理客诉
1. 进入客诉仲裁管理页面
2. 默认显示"待处理"页签
3. 查看红色徽标显示的待处理数量
4. 浏览工单列表，按提交时间倒序排列

### 场景 2: 筛选特定类型客诉
1. 选择投诉对象类型（企业/岗位/求职者）
2. 选择时间范围
3. 点击查询按钮
4. 查看筛选后的结果

### 场景 3: 审阅与仲裁
1. 点击工单行的"审阅与裁决"按钮
2. 抽屉打开，加载完整证据链
3. 查看投诉详情、证据材料、对象状态
4. 填写裁决结论（至少5个字符）
5. 配置惩戒措施：
   - 是否强制下架岗位
   - 扣减信用分数值
6. 点击"下发仲裁书"
7. 二次确认弹窗
8. 提交成功，抽屉关闭，列表刷新

### 场景 4: 查看已裁决工单
1. 切换到"已裁决"页签
2. 查看历史仲裁记录
3. 点击"审阅与裁决"可查看仲裁详情

## ⚠️ 注意事项

1. **证据格式**: evidence 字段为 JSONB 格式，支持灵活存储图片数组、文本描述、文件链接等
2. **信用分范围**: 建议扣分范围 5-30 分，前端限制 0-100 分
3. **下架操作**: 勾选下架后将立即生效，关联岗位状态变为 rejected
4. **审计留痕**: 所有仲裁操作都会记录到 operation_logs 表，支持追溯
5. **双向通知**: 仲裁结果会同时通知求职者和HR，确保信息透明
6. **权限校验**: 前端和后端都需要进行权限校验，防止越权操作

## 🚀 后续优化建议

1. **批量操作**: 支持多选工单批量仲裁
2. **导出功能**: 导出客诉列表为 Excel
3. **统计报表**: 客诉处理时效、仲裁成功率等统计
4. **消息模板**: 预设常用裁决结论模板
5. **证据分类**: 支持视频、文档等多种证据类型
6. **评论系统**: 管理员内部讨论工单处理方案
7. **时效监控**: 工单处理超时预警

## 📞 技术支持

如有接口对接问题，请检查：
1. 请求方法是否正确（POST/GET）
2. 请求头是否包含 Authorization token
3. 请求参数格式是否符合规范
4. 响应数据是否正确解析
