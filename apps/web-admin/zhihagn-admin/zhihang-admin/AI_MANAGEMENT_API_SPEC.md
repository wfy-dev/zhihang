# AI管理模块后端API接口规范

本文档描述了Admin端AI管理模块所需的所有后端API接口。前端页面已开发完成，需要后端提供相应的API支持。

## 目录

1. [AI质量监控模块](#1-ai质量监控模块)
2. [标注任务管理模块](#2-标注任务管理模块)
3. [面试监控模块](#3-面试监控模块)
4. [模型控制模块](#4-模型控制模块)
5. [模型版本管理模块](#5-模型版本管理模块)
6. [题库管理模块](#6-题库管理模块)

---

## 1. AI质量监控模块

### 1.1 获取人机评分偏差统计

**接口路径**: `GET /admin/ai/quality/deviation-stats`

**功能描述**: 返回今日AI面试场次、平均偏差率、待标注数等核心指标

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| startTime | string | 否 | 开始时间（YYYY-MM-DD HH:mm:ss） |
| endTime | string | 否 | 结束时间（YYYY-MM-DD HH:mm:ss） |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "todaySessionCount": 156,
    "avgDeviationRate": 8.5,
    "pendingAnnotationCount": 23,
    "completedAnnotationCount": 133
  }
}
```

### 1.2 分页查询面试会话列表

**接口路径**: `POST /admin/ai/quality/sessions/list`

**功能描述**: 支持按时间范围、偏差阈值、标注状态筛选面试会话

**请求体**:
```json
{
  "pageNum": 1,
  "pageSize": 20,
  "startTime": "2026-06-01 00:00:00",
  "endTime": "2026-06-04 23:59:59",
  "deviationThreshold": 15,
  "annotationStatus": "pending"
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 156,
    "records": [
      {
        "sessionId": 1001,
        "candidateName": "张三",
        "jobTitle": "Java开发工程师",
        "aiScore": 85,
        "hrScore": 82,
        "deviation": 3,
        "annotationStatus": "pending",
        "interviewTime": "2026-06-03 14:30:00"
      }
    ]
  }
}
```

### 1.3 指派标注任务给HR

**接口路径**: `POST /admin/ai/quality/assign-annotation`

**功能描述**: 管理员选择需要标注的面试会话和负责标注的HR

**请求体**:
```json
{
  "sessionId": 1001,
  "hrId": 301,
  "instruction": "请对该候选人的技术能力进行详细标注"
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "指派成功",
  "data": null
}
```

### 1.4 获取HR列表

**接口路径**: `GET /admin/ai/quality/hr-list`

**功能描述**: 用于指派标注任务时选择HR

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": [
    {
      "userId": 301,
      "username": "hr_xiaowang"
    },
    {
      "userId": 302,
      "username": "hr_lisa"
    }
  ]
}
```

---

## 2. 标注任务管理模块

### 2.1 获取标注任务列表

**接口路径**: `GET /admin/ai/annotation/task/list`

**功能描述**: 分页查询标注任务列表

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| pageNum | integer | 是 | 页码 |
| pageSize | integer | 是 | 每页条数 |
| status | string | 否 | 任务状态（pending/in_progress/completed/overdue） |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 50,
    "records": [
      {
        "task_id": 1,
        "task_name": "AI面试标注任务-20260603",
        "assigned_to": "hr_xiaowang",
        "status": "in_progress",
        "deadline": "2026-06-05 18:00:00",
        "progress": 60,
        "created_at": "2026-06-03 10:00:00"
      }
    ]
  }
}
```

### 2.2 获取标注任务详情

**接口路径**: `GET /admin/ai/annotation/task/detail/{taskId}`

**功能描述**: 获取指定标注任务的详细信息

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "task_id": 1,
    "task_name": "AI面试标注任务-20260603",
    "assigned_to": "hr_xiaowang",
    "status": "in_progress",
    "deadline": "2026-06-05 18:00:00",
    "progress": 60,
    "description": "对本周AI面试结果进行人工标注",
    "session_count": 20,
    "completed_count": 12,
    "created_at": "2026-06-03 10:00:00"
  }
}
```

### 2.3 重新指派标注任务

**接口路径**: `POST /admin/ai/annotation/task/reassign`

**功能描述**: 将标注任务重新指派给其他人员

**请求体**:
```json
{
  "taskId": 1,
  "assignedTo": "hr_lisa",
  "deadline": "2026-06-06 18:00:00",
  "remark": "原标注员请假，重新指派"
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "重新指派成功",
  "data": null
}
```

### 2.4 创建标注任务

**接口路径**: `POST /admin/ai/annotation/task/create`

**功能描述**: 创建新的标注任务

**请求体**:
```json
{
  "taskName": "AI面试标注任务-20260604",
  "assignedTo": "hr_xiaowang",
  "deadline": "2026-06-07 18:00:00",
  "description": "对昨日AI面试结果进行标注",
  "sessionIds": [1001, 1002, 1003]
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "创建成功",
  "data": {
    "taskId": 2
  }
}
```

---

## 3. 面试监控模块

### 3.1 获取面试监控统计数据

**接口路径**: `GET /admin/ai/interview/monitor/stats`

**功能描述**: 获取面试效果/准确率监控的核心统计指标

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "todaySessions": 156,
    "avgScore": 78.5,
    "modelAccuracy": 85.2,
    "satisfaction": 92.0
  }
}
```

### 3.2 获取面试监控列表

**接口路径**: `GET /admin/ai/interview/monitor/list`

**功能描述**: 分页查询面试监控列表

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| pageNum | integer | 是 | 页码 |
| pageSize | integer | 是 | 每页条数 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 156,
    "records": [
      {
        "session_id": 1001,
        "candidate": "张三",
        "position": "Java开发工程师",
        "ai_score": 85,
        "human_score": 82,
        "deviation": 3,
        "interview_time": "2026-06-03 14:30:00"
      }
    ]
  }
}
```

### 3.3 获取面试详情

**接口路径**: `GET /admin/ai/interview/detail/{sessionId}`

**功能描述**: 获取指定面试会话的详细信息

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "session_id": 1001,
    "candidate": "张三",
    "position": "Java开发工程师",
    "interview_time": "2026-06-03 14:30:00",
    "ai_score": 85,
    "human_score": 82,
    "deviation": 3,
    "model_accuracy": 85.2,
    "duration": 45,
    "interviewer": "AI面试官",
    "result": "通过",
    "summary": "候选人技术基础扎实，沟通能力良好，建议录用"
  }
}
```

---

## 4. 模型控制模块

### 4.1 查询模型版本列表

**接口路径**: `GET /admin/model/versions/list`

**功能描述**: 分页查询指定模型的版本列表

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| modelName | string | 是 | 模型名称（job_recommendation/ai_interviewer/resume_parsing） |
| pageNum | integer | 是 | 页码 |
| pageSize | integer | 是 | 每页条数 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 10,
    "records": [
      {
        "modelId": 1,
        "version": "v2.1.0",
        "modelName": "job_recommendation",
        "status": "gray",
        "grayRatio": 30,
        "metrics": {
          "accuracy": 0.8523,
          "auc": 0.9124,
          "latency": 45.2
        },
        "createdAt": "2026-06-01 10:00:00"
      }
    ]
  }
}
```

### 4.2 调整灰度流量比例

**接口路径**: `POST /admin/model/gray-ratio/adjust`

**功能描述**: 调整模型的灰度流量比例

**请求体**:
```json
{
  "modelId": 1,
  "grayRatio": 50
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "灰度流量已调整为 50%",
  "data": null
}
```

### 4.3 一键回滚模型

**接口路径**: `POST /admin/model/rollback`

**功能描述**: 将模型回滚到历史稳定版本

**请求体**:
```json
{
  "modelId": 1,
  "targetStableModelId": 2
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "模型回滚成功",
  "data": null
}
```

---

## 5. 模型版本管理模块

### 5.1 手动触发模型训练

**接口路径**: `POST /admin/model/train/trigger`

**功能描述**: 手动触发模型训练任务

**请求体**:
```json
{
  "modelName": "面试评估模型",
  "trainingParams": "{\"epochs\": 10, \"batchSize\": 32, \"learningRate\": 0.001}",
  "description": "优化模型准确率"
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "训练任务已创建",
  "data": {
    "taskId": 1001
  }
}
```

### 5.2 查询训练任务历史

**接口路径**: `GET /admin/model/train/history`

**功能描述**: 分页查询训练任务历史记录

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| modelName | string | 否 | 模型名称 |
| status | string | 否 | 任务状态（pending/running/success/failed/cancelled） |
| pageNum | integer | 是 | 页码 |
| pageSize | integer | 是 | 每页条数 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 50,
    "records": [
      {
        "taskId": 1001,
        "modelName": "面试评估模型",
        "triggerTypeDesc": "手动触发",
        "status": "success",
        "statusDesc": "成功",
        "progress": 100,
        "durationDesc": "2小时30分钟",
        "createdAt": "2026-06-03 10:00:00"
      }
    ]
  }
}
```

### 5.3 获取训练任务详情

**接口路径**: `GET /admin/model/train/detail/{taskId}`

**功能描述**: 获取指定训练任务的详细信息

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "taskId": 1001,
    "modelName": "面试评估模型",
    "triggerType": "manual",
    "triggerTypeDesc": "手动触发",
    "status": "success",
    "statusDesc": "成功",
    "progress": 100,
    "startTime": "2026-06-03 10:00:00",
    "endTime": "2026-06-03 12:30:00",
    "durationDesc": "2小时30分钟",
    "metrics": {
      "accuracy": 0.8623,
      "loss": 0.1234
    },
    "logUrl": "http://oss.zhihang.com/logs/train_1001.log"
  }
}
```

### 5.4 取消训练任务

**接口路径**: `POST /admin/model/train/cancel/{taskId}`

**功能描述**: 取消指定的训练任务

**响应示例**:
```json
{
  "code": 200,
  "msg": "任务已取消",
  "data": null
}
```

### 5.5 获取训练调度配置列表

**接口路径**: `GET /admin/model/train/schedule/list`

**功能描述**: 分页查询训练调度配置列表

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| pageNum | integer | 是 | 页码 |
| pageSize | integer | 是 | 每页条数 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 5,
    "records": [
      {
        "scheduleId": 1,
        "modelName": "面试评估模型",
        "cronExpression": "0 0 2 * * 1",
        "cronDescription": "每周一凌晨2点执行",
        "isActive": true,
        "nextRunTime": "2026-06-09 02:00:00",
        "description": "每周自动训练面试评估模型"
      }
    ]
  }
}
```

### 5.6 保存训练调度配置

**接口路径**: `POST /admin/model/train/schedule/save`

**功能描述**: 新增或更新训练调度配置

**请求体**:
```json
{
  "scheduleId": null,
  "modelName": "面试评估模型",
  "cronExpression": "0 0 2 * * 1",
  "isActive": true,
  "description": "每周自动训练面试评估模型"
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "调度配置保存成功",
  "data": {
    "scheduleId": 2
  }
}
```

### 5.7 启用/禁用训练调度

**接口路径**: `POST /admin/model/train/schedule/toggle`

**功能描述**: 启用或禁用指定的训练调度配置

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| scheduleId | integer | 是 | 调度ID |
| isActive | boolean | 是 | 是否启用 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "调度已启用",
  "data": null
}
```

### 5.8 删除训练调度配置

**接口路径**: `DELETE /admin/model/train/schedule/delete/{scheduleId}`

**功能描述**: 删除指定的训练调度配置

**响应示例**:
```json
{
  "code": 200,
  "msg": "调度配置已删除",
  "data": null
}
```

---

## 6. 题库管理模块

### 6.1 分页查询题库列表

**接口路径**: `GET /admin/question/list`

**功能描述**: 分页查询公共面试大题库

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| category | string | 否 | 题目分类 |
| difficulty | integer | 否 | 难度等级（1-5） |
| keyword | string | 否 | 题目关键词 |
| pageNum | integer | 是 | 页码 |
| pageSize | integer | 是 | 每页条数 |

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 500,
    "records": [
      {
        "questionId": 1,
        "category": "JavaScript",
        "difficulty": 3,
        "questionText": "请解释JavaScript中的闭包概念及其应用场景",
        "referenceAnswer": "闭包是指有权访问另一个函数作用域中变量的函数...",
        "usageCount": 156,
        "avgScore": 78.5,
        "createdAt": "2026-05-01 10:00:00"
      }
    ]
  }
}
```

### 6.2 获取题目详情

**接口路径**: `GET /admin/question/{id}`

**功能描述**: 获取指定题目的详细信息

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "questionId": 1,
    "category": "JavaScript",
    "difficulty": 3,
    "questionText": "请解释JavaScript中的闭包概念及其应用场景",
    "referenceAnswer": "闭包是指有权访问另一个函数作用域中变量的函数...",
    "usageCount": 156,
    "avgScore": 78.5,
    "createdAt": "2026-05-01 10:00:00",
    "updatedAt": "2026-06-01 14:30:00"
  }
}
```

### 6.3 新增题目

**接口路径**: `POST /admin/question`

**功能描述**: 向题库中新增一道题目

**请求体**:
```json
{
  "category": "JavaScript",
  "difficulty": 3,
  "questionText": "请解释JavaScript中的闭包概念及其应用场景",
  "referenceAnswer": "闭包是指有权访问另一个函数作用域中变量的函数..."
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "新增成功",
  "data": {
    "questionId": 501
  }
}
```

### 6.4 更新题目

**接口路径**: `PUT /admin/question/{id}`

**功能描述**: 更新指定题目的信息

**请求体**:
```json
{
  "category": "JavaScript",
  "difficulty": 4,
  "questionText": "请深入解释JavaScript中的闭包概念、原理及应用场景",
  "referenceAnswer": "闭包是指有权访问另一个函数作用域中变量的函数..."
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "更新成功",
  "data": null
}
```

### 6.5 删除题目

**接口路径**: `DELETE /admin/question/{id}`

**功能描述**: 从题库中删除指定题目

**响应示例**:
```json
{
  "code": 200,
  "msg": "删除成功",
  "data": null
}
```

### 6.6 批量删除题目

**接口路径**: `DELETE /admin/question/batch`

**功能描述**: 批量删除题库中的题目

**请求体**:
```json
{
  "ids": [1, 2, 3, 4, 5]
}
```

**响应示例**:
```json
{
  "code": 200,
  "msg": "批量删除成功，共删除5道题目",
  "data": null
}
```

### 6.7 获取所有分类列表

**接口路径**: `GET /admin/question/categories`

**功能描述**: 获取题库中所有的题目分类

**响应示例**:
```json
{
  "code": 200,
  "msg": "success",
  "data": [
    { "value": "JavaScript", "label": "JavaScript" },
    { "value": "Vue.js", "label": "Vue.js" },
    { "value": "React", "label": "React" },
    { "value": "Node.js", "label": "Node.js" },
    { "value": "Database", "label": "数据库" },
    { "value": "Algorithm", "label": "算法与数据结构" }
  ]
}
```

---

## 附录

### A. 通用响应格式

所有API接口统一使用以下响应格式：

```json
{
  "code": 200,
  "msg": "success",
  "data": {}
}
```

**字段说明**:
- `code`: 响应状态码，200表示成功，其他表示失败
- `msg`: 响应消息，成功时为"success"，失败时为错误信息
- `data`: 响应数据，具体结构根据接口而定

### B. 常见错误码

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 禁止访问 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

### C. 权限标识

各功能模块对应的权限标识（用于前端按钮级权限控制）：

| 功能模块 | 权限标识 |
|----------|----------|
| AI质量监控 - 指派标注 | sys:ai:quality |
| 标注任务管理 - 全部操作 | sys:ai:annotation |
| 面试监控 - 查看详情 | sys:ai:interview |
| 模型控制 - 灰度调整 | sys:model:deploy |
| 模型控制 - 回滚 | sys:model:rollback |
| 模型训练 - 手动触发 | sys:model:train |
| 模型训练 - 调度管理 | sys:model:schedule |
| 题库管理 - 增删改查 | sys:question:action |

---

## 注意事项

1. **日期时间格式**: 所有日期时间字段统一使用 `YYYY-MM-DD HH:mm:ss` 格式
2. **分页参数**: 所有分页接口统一使用 `pageNum` 和 `pageSize` 作为分页参数
3. **数据脱敏**: 涉及用户隐私的数据需要进行脱敏处理
4. **日志记录**: 所有写操作（创建、更新、删除）需要记录操作日志
5. **并发控制**: 对于灰度调整、模型回滚等关键操作，需要添加乐观锁或分布式锁防止并发问题

---

## 开发进度

- [x] 前端页面开发完成
- [x] API接口定义完成
- [ ] 后端接口实现（待开发）
- [ ] 联调测试（待进行）
- [ ] 上线部署（待进行）

---

**文档版本**: v1.0  
**最后更新**: 2026-06-04  
**维护人**: Qoder
