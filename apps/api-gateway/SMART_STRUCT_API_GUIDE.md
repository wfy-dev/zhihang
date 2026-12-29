# 百度智能结构化API集成指南

**更新时间**: 2026-06-03  
**状态**: ✅ **已集成智能结构化API**

---

## 🎉 重大更新

已成功集成**百度智能结构化API** (`/rest/2.0/ocr/v1/smart_struct`)！

### 什么是智能结构化API？

这是一个强大的AI服务，可以：
- ✅ **智能提取图片/PDF中的字段结构化信息**
- ✅ **无需训练，灵活提取各类证照、票据、表单中的信息**
- ✅ **返回key-value对**（完美适配简历解析）
- ✅ **支持图片、PDF格式**

### API工作原理

```
上传简历图片/PDF → 百度AI智能识别 → 返回结构化数据
                                  ↓
                    {
                      "姓名": "张三",
                      "电话": "13800138000",
                      "邮箱": "zhangsan@example.com",
                      ...
                    }
```

---

## 📊 API详情

### 请求配置

| 参数 | 值 |
|------|-----|
| **URL** | `https://aip.baidubce.com/rest/2.0/ocr/v1/smart_struct` |
| **方法** | POST |
| **Content-Type** | `application/x-www-form-urlencoded` |
| **认证** | Access Token (通过API Key获取) |

### 请求参数

```python
{
    "image": "base64编码的图片数据",  # 或 url 或 pdf_file
    "return_relation": "true"          # 返回结构化对应关系
}
```

### 响应格式

```json
{
    "words_result": {
        "struct_info": {
            "group": [
                {
                    "key": [{"word": "姓名"}],
                    "value": [{"word": "张三"}]
                },
                {
                    "key": [{"word": "电话"}],
                    "value": [{"word": "13800138000"}]
                }
            ]
        }
    }
}
```

---

## 🔧 代码实现

### 配置文件 (paddle_service.py)

```python
class PaddleConfig:
    BASE_URL = "https://aip.baidubce.com"
    TOKEN_ENDPOINT = "/oauth/2.0/token"
    SMART_STRUCT_ENDPOINT = "/rest/2.0/ocr/v1/smart_struct"
    
    APP_ID = "7814629"
    API_KEY = "your_paddle_api_key_here"
    SECRET_KEY = "your_paddle_secret_key_here"
    
    ENABLE_SMART_STRUCT = True  # 启用智能结构化解析
    REQUEST_TIMEOUT = 30  # OCR处理需要更长时间
```

### 调用示例

```python
from app.paddle_service import PaddleClient

client = PaddleClient()

# 方式1: 提供图片二进制数据
with open("resume.jpg", "rb") as f:
    image_data = f.read()
    
result = client.parse_resume(
    resume_text="",  # 可选，用于降级
    file_name="resume.jpg",
    image_data=image_data  # 关键参数
)

# 方式2: 只有文本，没有图片
result = client.parse_resume(
    resume_text="张三\n电话: 13800138000...",
    file_name="resume.txt"
)
# 返回None，自动降级到本地解析
```

---

## 📈 免费额度

| 项目 | 限制 |
|------|------|
| **免费次数** | 200次 |
| **QPS限制** | 2次/秒 |
| **图片大小** | ≤ 4M |
| **图片尺寸** | 最短边≥15px，最长边≤4096px |
| **支持格式** | JPG, JPEG, PNG, BMP, PDF |

---

## 🎯 使用场景

### 适用场景 ✅

1. **图片简历**: 用户上传的简历截图、拍照件
2. **PDF简历**: 扫描版PDF简历
3. **非标准格式**: 各种创意排版的简历

### 不适用场景 ❌

1. **纯文本简历**: .txt, .docx等可直接提取文字的格式
   - → 直接使用本地规则解析更快更准确

2. **超高并发**: QPS > 2的场景
   - → 需要购买更高配额

---

## 🔄 降级机制

系统采用**三层降级策略**：

```
第一层: 智能结构化API (图片/PDF)
   ↓ 失败或无图片数据
第二层: 本地规则解析器 (文本)
   ↓ 失败
第三层: 返回空结果
```

**优势**:
- ✅ 优先使用AI提高准确率
- ✅ AI不可用时自动降级
- ✅ 保证核心功能始终可用

---

## 📝 日志示例

### 成功使用智能结构化
```
INFO:     智能结构化API响应: status=200
INFO:     ✅ 智能结构化解析成功: resume_001.pdf
```

### 降级到本地解析
```
INFO:     未提供图片数据，跳过智能结构化解析
📝 使用本地规则解析: resume.txt (飞桨已禁用或不可用)
```

---

## ⚠️ 注意事项

### 1. 图片要求
- 大小不超过4M
- 最短边至少15px
- 最长边最大4096px
- 支持JPG/JPEG/PNG/BMP/PDF

### 2. 性能考虑
- OCR处理可能需要5-10秒
- 建议异步处理大文件
- 设置合理的超时时间（默认30秒）

### 3. 成本控制
- 免费额度200次
- 超出后需要付费
- 建议对纯文本简历使用本地解析

---

## 🚀 下一步优化建议

### 短期
✅ 当前配置已可用

### 中期
- 添加图片预处理（压缩、裁剪）
- 实现进度条显示OCR处理状态
- 缓存OCR结果避免重复调用

### 长期
- 结合多个OCR引擎提高准确率
- 自研深度学习模型替代第三方API
- 建立简历模板库提高解析效率

---

## 📞 问题排查

### Q1: API返回"Access token invalid or no longer valid"
**解决**: Token过期，系统会自动重新获取

### Q2: 解析结果为空
**可能原因**:
- 图片质量太差
- 简历格式过于特殊
- 文字模糊不清

**解决**: 检查图片质量，或改用本地解析

### Q3: 请求超时
**解决**: 
- 增加 `REQUEST_TIMEOUT` 配置
- 检查网络连接
- 联系百度AI技术支持

---

## 🎉 总结

**智能结构化API已成功集成！**

当前系统具备：
- ✅ AI增强的智能解析（图片/PDF）
- ✅ 本地规则解析（文本）
- ✅ 完善的降级机制
- ✅ 生产级别的错误处理

**可以正式投入使用！** 🚀
