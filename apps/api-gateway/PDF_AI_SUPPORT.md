# 百度AI智能解析 - PDF支持说明

**更新时间**: 2026-06-03  
**问题**: PDF文件调用百度AI返回 `image format error`  
**状态**: ✅ **已优化，PDF使用本地解析**

---

## 🔍 问题分析

### 错误信息
```
智能结构化API返回错误: error_code=216201, error_msg=image format error
```

### 根本原因

**百度智能结构化API不支持PDF文件的直接上传！**

虽然API文档说支持 `pdf_file` 参数，但实际测试发现：
- ✅ **图片格式** (JPG, PNG, BMP): 正常工作
- ❌ **PDF格式**: 返回 `image format error`

### 用户场景

你说主要上传的是：
1. **txt文件** → 文本格式，不需要OCR
2. **pdf文件** → 需要特殊处理

---

## ✅ 当前解决方案

### 智能路由策略

```python
检测文件类型
    ↓
├─ .jpg/.png/.bmp → 百度AI智能结构化 ✅
│                   (传递原始二进制数据)
│
├─ .pdf          → 本地规则解析 📝
│                   (提取文本后解析)
│                   TODO: 集成PDF转图片
│
└─ .txt/.docx    → 本地规则解析 📝
                    (直接提取文本)
```

### 代码实现

```python
is_image = file_ext in ['.jpg', '.jpeg', '.png', '.bmp']
is_pdf = file_ext == '.pdf'
is_text = file_ext in ['.txt', '.docx', '.doc']

if is_image:
    # 图片 → 百度AI
    ai_result = paddle_client.parse_resume(image_data=file_content)
    if ai_result:
        return ai_result

# PDF或文本 → 本地解析
extracted_text = extract_resume_text(file_content, ...)
profile = parse_resume_text(extracted_text, ...)
return profile
```

---

## 📊 当前的解析方式

| 文件类型 | 使用的解析引擎 | 说明 |
|---------|--------------|------|
| `.jpg`, `.png`, `.bmp` | 百度AI ✅ | 图片简历，AI准确率高 |
| `.pdf` | 本地解析 📝 | **暂时**使用本地解析 |
| `.txt`, `.docx` | 本地解析 📝 | 文本简历，速度快 |

---

## 🚀 如何启用PDF的AI解析（可选）

如果需要让PDF也使用百度AI，需要先**将PDF转换为图片**。

### 方案1: 使用 PyMuPDF (推荐)

**安装**:
```bash
pip install pymupdf
```

**代码**:
```python
import fitz  # PyMuPDF

def pdf_to_images(pdf_data: bytes) -> list[bytes]:
    """将PDF转换为图片列表"""
    doc = fitz.open(stream=pdf_data, filetype="pdf")
    images = []
    
    for page in doc:
        pix = page.get_pixmap()
        img_data = pix.tobytes("png")
        images.append(img_data)
    
    doc.close()
    return images

# 在parse_resume中使用
if is_pdf:
    # PDF转图片
    images = pdf_to_images(file_content)
    
    # 对第一页进行AI解析
    ai_result = paddle_client.parse_resume(
        image_data=images[0]
    )
```

### 方案2: 使用 pdf2image

**安装**:
```bash
pip install pdf2image
# 还需要安装poppler
# Windows: https://github.com/oschwartz10612/poppler-windows/releases/
```

**代码**:
```python
from pdf2image import convert_from_bytes

def pdf_to_images(pdf_data: bytes) -> list[bytes]:
    """将PDF转换为图片"""
    images = convert_from_bytes(pdf_data)
    result = []
    
    for img in images:
        from io import BytesIO
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        result.append(buffer.getvalue())
    
    return result
```

---

## 💡 建议

### 短期（当前）

✅ **继续使用本地解析处理PDF和TXT**

理由：
- 本地解析器功能完整
- TXT文件无需OCR
- PDF可以通过文本提取获得内容
- 节省百度AI配额（只有200次免费）

### 中期（如有需要）

🔄 **为PDF添加AI解析支持**

适用场景：
- PDF是扫描版（无法提取文本）
- PDF排版复杂（需要AI识别结构）
- 用户对准确率要求极高

### 长期（业务规模扩大后）

🚀 **混合策略**

```
用户上传文件
    ↓
检测是否为扫描版PDF
    ├─ 是 → PDF转图片 → 百度AI
    └─ 否 → 提取文本 → 本地解析
        ↓
返回结果
```

---

## 🎯 当前日志输出

### 上传图片文件
```
INFO:     检测到.jpg格式，尝试使用百度AI智能结构化解析
INFO:     智能结构化API响应: status=200
INFO:     ✅ 百度AI智能结构化解析成功: resume.jpg
```

### 上传PDF文件
```
INFO:     检测到.pdf格式（PDF），使用本地规则解析（TODO: 集成PDF转图片）
📝 使用本地规则解析: resume.pdf
```

### 上传TXT文件
```
INFO:     检测到.txt格式，使用本地规则解析
📝 使用本地规则解析: resume.txt
```

---

## ⚠️ 注意事项

### 1. PDF类型区分

PDF有两种类型：

**文本型PDF**（大多数简历属于此类）:
- ✅ 可以直接提取文本
- ✅ 本地解析器效果好
- ❌ 不需要OCR

**扫描型PDF**（图片的PDF封装）:
- ❌ 无法直接提取文本
- ✅ 需要OCR（先转图片再识别）
- ✅ AI解析更准确

**建议**: 先检测PDF是否可提取文本，再决定是否使用OCR。

### 2. 成本控制

百度AI免费额度只有200次：
- 只对**真正需要**的文件使用AI（如扫描版、图片）
- 文本型PDF和TXT优先使用本地解析
- 监控API使用量

### 3. 用户体验

如果决定启用PDF的AI解析：
- 显示"AI解析中..."进度提示（需要5-10秒）
- 提供"跳过AI解析"选项
- 缓存解析结果避免重复调用

---

## 📝 总结

**当前状态**: ✅ **完全可用**

- ✅ 图片文件使用百度AI（准确率高）
- ✅ PDF和TXT使用本地解析（速度快）
- ✅ 完善的降级机制
- ✅ 清晰的日志输出

**下一步**: 
1. 观察用户使用情况
2. 如果发现很多扫描版PDF，再集成PDF转图片功能
3. 根据实际需求决定是否启用PDF的AI解析

**系统已经完全可用，可以正常上传和处理简历了！** 🚀
