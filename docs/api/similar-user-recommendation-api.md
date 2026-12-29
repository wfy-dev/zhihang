
# 相似用户推荐引擎接口（v1）
## 1. 目标
根据用户能力画像计算用户间的余弦相似度，筛选 Top-K 相似用户，并聚合相似用户群的行为，生成协同推荐的岗位和面经列表。

## 2. 服务地址
- 本地默认：`http://127.0.0.1:8000`
- Swagger 文档：`http://127.0.0.1:8000/docs`

## 3. 接口列表
### 3.1 健康检查
- 方法：`GET`
- 路径：`/health`
- 返回示例：
```json
{
  "status": "ok"
}
```

### 3.2 获取相似用户列表
- 方法：`POST`
- 路径：`/api/v1/recommend/similar-users`
- 入参说明：

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| `user_id` | int | 是 | - | 目标用户 ID |
| `top_k` | int | 否 | 10 | 返回的相似用户数量（1~50） |

请求示例：
```json
{
  "user_id": 101,
  "top_k": 5
}
```

响应示例：
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "user_id": 104,
      "real_name": "赵六",
      "similarity": 0.9583,
      "desired_job": "后端开发工程师"
    },
    {
      "user_id": 112,
      "real_name": "陈十四",
      "similarity": 0.9514,
      "desired_job": "后端开发工程师"
    }
  ],
  "total": 5
}
```

### 3.3 获取协同推荐岗位
- 方法：`POST`
- 路径：`/api/v1/recommend/similar-users/jobs`
- 入参说明：

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| `user_id` | int | 是 | - | 目标用户 ID |
| `top_k` | int | 否 | 10 | 返回的岗位数量（1~50） |

请求示例：
```json
{
  "user_id": 101,
  "top_k": 5
}
```

响应示例：
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "job_id": 1,
      "title": "Java后端开发工程师",
      "company": "字节跳动",
      "heat": 3,
      "reason": "与您相似的用户中有 3 人关注了该岗位"
    },
    {
      "job_id": 3,
      "title": "Java高级工程师",
      "company": "腾讯",
      "heat": 2,
      "reason": "与您相似的用户中有 2 人关注了该岗位"
    }
  ],
  "total": 2
}
```

### 3.4 获取协同推荐面经
- 方法：`POST`
- 路径：`/api/v1/recommend/similar-users/interviews`
- 入参说明：

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| `user_id` | int | 是 | - | 目标用户 ID |
| `top_k` | int | 否 | 10 | 返回的面经数量（1~50） |

请求示例：
```json
{
  "user_id": 101,
  "top_k": 5
}
```

响应示例：
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "post_id": 1,
      "title": "字节Java后端二面面经",
      "company": "字节跳动",
      "heat": 2,
      "reason": "与您相似的用户中有 2 人收藏了该面经"
    }
  ],
  "total": 1
}
```

## 4. 错误码说明

| 状态码 | 含义 | 触发场景 |
|--------|------|----------|
| 200 | 成功 | 正常返回结果 |
| 400 | 请求参数错误 | user_id 为负数或 top_k 超出范围 |
| 404 | 用户不存在 | 数据库中查不到该 user_id 的画像数据 |
| 422 | 请求体验证失败 | JSON 格式错误或缺少必填字段 |
| 500 | 服务器内部错误 | 数据库异常或算法异常 |

错误响应示例：
```json
{
  "detail": "用户不存在或没有画像数据"
}
```

## 5. 启动方式
```bash
# 安装依赖
pip install -r requirements.txt
```