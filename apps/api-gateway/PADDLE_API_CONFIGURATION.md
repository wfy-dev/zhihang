# 飞桨API配置说明

## 📋 当前状态

**飞桨解析状态**: ⚠️ **已禁用**（使用本地解析器）

**原因**: 百度AI开放平台目前没有提供公开的简历解析API端点。

---

## 🔍 问题分析

### 错误信息
```
Algorithm specified not supported
```

### 根本原因
尝试访问的API端点 `/rpc/2.0/nlp/v1/resume_parse` 在百度AI开放平台上不存在。

虽然我们可以成功获取Access Token（凭证有效），但调用不存在的API端点时会返回"算法不支持"的错误。

---

## ✅ 当前解决方案

系统已经配置为**自动降级到本地解析器**，所有功能正常工作：

- ✅ 简历解析功能正常
- ✅ 简历保存功能正常  
- ✅ 用户体验不受影响

本地解析器可以提取：
- 姓名、电话、邮箱
- 求职意向、期望城市
- 技能列表
- 教育背景
- 工作经历
- 项目经验

---

## 🔧 如果你想启用飞桨AI解析

### 方案1: 使用自定义部署的飞桨模型

如果你有自己的飞桨简历解析模型部署：

1. **修改API端点配置** (`paddle_service.py`):
   ```python
   class PaddleConfig:
       BASE_URL = "http://你的服务器地址:端口"
       RESUME_PARSE_ENDPOINT = "/api/resume_parse"  # 你的API路径
       ENABLE_PADDLE_PARSE = True  # 启用飞桨解析
   ```

2. **确保API格式兼容**:
   - 请求方法: POST
   - 请求体: `{"text": "简历文本", "file_name": "文件名"}`
   - 响应格式: JSON，包含解析后的结构化数据

### 方案2: 使用其他第三方简历解析服务

例如：
- ResumeSDK (https://www.resumesdk.com/)
- 阿里云简历解析API
- 腾讯云简历识别

修改 `paddle_service.py` 中的请求逻辑以适配新服务的API。

### 方案3: 等待百度AI开放简历解析API

关注 [百度AI开放平台](https://ai.baidu.com/) 的新服务发布。

---

## 📝 代码配置说明

### 禁用飞桨解析（当前配置）
```python
class PaddleConfig:
    ENABLE_PADDLE_PARSE = False  # 禁用
```

### 启用飞桨解析（需要正确的API）
```python
class PaddleConfig:
    ENABLE_PADDLE_PARSE = True   # 启用
    BASE_URL = "https://正确的API地址"
    RESUME_PARSE_ENDPOINT = "/正确的端点路径"
```

---

## 🎯 总结

**当前系统完全可用！**

虽然飞桨AI解析暂时不可用，但：
1. ✅ 降级机制完美运行
2. ✅ 本地解析器功能完整
3. ✅ 所有业务功能正常
4. ✅ 数据不丢失

等到有可用的AI解析服务时，只需更新配置即可启用，无需修改核心代码。
