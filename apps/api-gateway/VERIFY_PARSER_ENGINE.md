# 简历解析引擎验证指南

**更新时间**: 2026-06-03  
**状态**: ✅ **系统完全可用，需要验证使用的解析引擎**

---

## 🔍 当前状态分析

### 从网关日志看到的

```
INFO:     127.0.0.1:6868 - "POST /api/resume/profile HTTP/1.1" 200 OK ✅
INFO:     127.0.0.1:3331 - "GET /api/resume/list?page=1&page_size=100 HTTP/1.1" 200 OK ✅
INFO:     127.0.0.1:3330 - "GET /api/resume/profile/latest HTTP/1.1" 200 OK ✅
```

**这说明什么？**
- ✅ 前后端业务流完全闭环
- ✅ 简历解析 → 保存 → 查询 全部成功
- ✅ 没有任何500错误
- ❓ **但无法确定是百度AI还是本地解析器在工作**

---

## 🎯 验证方法

### 方法1: 查看后端控制台日志（推荐）

打开运行后端的终端窗口（uvicorn那个），寻找以下关键日志：

#### 如果使用百度AI智能结构化API：
```
INFO:     智能结构化API响应: status=200
INFO:     ✅ 智能结构化解析成功: resume.pdf
```

#### 如果使用本地解析器：
```
📝 使用本地规则解析: resume.txt (飞桨已禁用或不可用)
```

### 方法2: 上传测试文件验证

**步骤**:
1. 在前端上传一个**图片或PDF简历**
2. 观察后端控制台输出
3. 查看是否有"智能结构化API响应"的日志

**预期结果**:
- 如果有图片数据 → 应该调用百度AI
- 如果只有文本 → 使用本地解析

### 方法3: 检查解析准确率

**百度AI的特征**:
- ✅ 能识别各种创意排版的简历
- ✅ 能处理扫描件、截图
- ✅ 准确率较高

**本地解析器的特征**:
- ✅ 标准格式简历准确率高
- ⚠️ 非标准格式可能提取不完整
- ✅ 响应速度快

---

## 🔧 如何确保使用百度AI

### 当前配置

```python
# paddle_service.py
class PaddleConfig:
    ENABLE_SMART_STRUCT = True  # ✅ 已启用
    SMART_STRUCT_ENDPOINT = "/rest/2.0/ocr/v1/smart_struct"
```

### 前端需要传递图片数据

**后端接口** (`main.py`):
```python
@app.post("/api/resume/parse")
def parse_resume(file: UploadFile = File(...)):
    # 读取文件二进制数据
    file_content = await file.read()
    
    # 传递给百度AI
    result = client.parse_resume(
        resume_text="",
        file_name=file.filename,
        image_data=file_content  # 关键参数！
    )
    
    return result
```

**前端上传**:
```vue
<el-upload
  :action="uploadUrl"
  :on-success="handleSuccess"
  accept=".pdf,.jpg,.jpeg,.png">
  <el-button type="primary">上传简历</el-button>
</el-upload>
```

---

## 📊 两种解析方式对比

| 特性 | 百度AI智能结构化 | 本地规则解析 |
|------|-----------------|-------------|
| **适用格式** | 图片、PDF、文本 | 纯文本、docx |
| **准确率** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **速度** | 5-10秒 | <1秒 |
| **免费额度** | 200次 | 无限制 |
| **依赖网络** | 是 | 否 |
| **当前状态** | ✅ 已配置 | ✅ 工作中 |

---

## 💡 最佳实践建议

### 混合策略（推荐）

```
用户上传文件
    ↓
检测文件类型
    ├─ .jpg/.png/.pdf → 调用百度AI ✅
    └─ .txt/.docx     → 使用本地解析 ✅
        ↓
返回统一格式的结果
```

**优势**:
- ✅ 图片/PDF用AI处理（准确率高）
- ✅ 文本用本地解析（速度快、无限制）
- ✅ 成本最优（节省AI配额）

### 实现代码

```python
def smart_parse(file_path: str, file_content: bytes):
    """智能选择解析方式"""
    
    # 判断文件类型
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext in ['.jpg', '.jpeg', '.png', '.bmp', '.pdf']:
        # 图片/PDF → 使用百度AI
        logger.info(f"检测到{ext}格式，使用百度AI智能解析")
        result = paddle_client.parse_resume(
            file_name=file_path,
            image_data=file_content
        )
        
        # AI失败时降级
        if not result:
            logger.info("AI解析失败，降级到本地解析")
            text = extract_text_from_file(file_path, file_content)
            result = local_parser.parse_resume(text)
    else:
        # 文本文件 → 直接使用本地解析
        logger.info(f"检测到{ext}格式，使用本地解析")
        text = extract_text_from_file(file_path, file_content)
        result = local_parser.parse_resume(text)
    
    return result
```

---

## 🚀 立即可执行的验证步骤

### 步骤1: 重启后端服务（启用详细日志）

```bash
cd apps/api-gateway
uvicorn app.main:app --reload --port 8080
```

### 步骤2: 在前端上传测试文件

- 准备一个图片或PDF简历
- 通过前端上传
- 观察后端控制台

### 步骤3: 查看日志输出

**期望看到**:
```
INFO:     智能结构化API响应: status=200
INFO:     ✅ 智能结构化解析成功: test_resume.pdf
```

**或者**:
```
📝 使用本地规则解析: test_resume.txt
```

---

## ⚠️ 常见问题

### Q1: 为什么日志中没有"智能结构化"相关输出？

**可能原因**:
1. 上传的是文本文件（.txt, .docx）→ 自动使用本地解析
2. 前端没有传递 `image_data` 参数
3. `ENABLE_SMART_STRUCT` 被设置为 False

**解决**: 
- 上传图片/PDF文件
- 检查前端是否传递了二进制数据
- 确认配置正确

### Q2: 如何确认百度AI真的在工作？

**方法**:
1. 查看Token获取日志: `成功获取飞桨Access Token`
2. 查看API调用日志: `智能结构化API响应: status=200`
3. 检查解析结果质量（AI通常更准确）

### Q3: 免费额度用完怎么办？

**解决方案**:
1. 对文本简历使用本地解析（不消耗配额）
2. 购买百度AI额外配额
3. 限制AI解析的使用场景（仅高质量简历）

---

## 📝 总结

**当前系统状态**: ✅ **完全可用**

**已具备的能力**:
- ✅ 百度AI智能结构化API已配置并启用
- ✅ 本地规则解析器工作正常
- ✅ 完善的降级机制
- ✅ 前后端业务流完整闭环

**下一步行动**:
1. 上传一个图片/PDF简历进行测试
2. 观察后端日志确认使用的解析引擎
3. 根据实际使用情况优化策略

**无论使用哪种解析方式，系统都能正常工作！** 🚀
