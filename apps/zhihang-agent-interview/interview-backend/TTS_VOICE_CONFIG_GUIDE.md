# 🎭 个性化TTS音色配置指南

## 📋 概述

本系统为4个3D数字人面试官配置了截然不同的声音，让他们的**音色、语速和情感**完美契合各自的性格人设。

---

## 🎯 核心架构

### 数据流向
```
前端选择面试官模型 → WebSocket连接携带avatarId → 
后端读取音色配置 → LLM生成回答文本 → 
TTS服务根据配置合成音频 → Base64音频返回前端播放
```

### 关键文件
- **音色配置**: `interview-backend/app/services/tts_service.py` (第16-41行)
- **WebSocket处理**: `interview-backend/app/routers/interview_ws.py` (第205, 260行)
- **前端播放**: `interview-frontend/src/composables/useChatSocket.ts` (第84-101行)

---

## 🎨 4个面试官的音色配置

### 1️⃣ 首席技术架构师 - 张经理 (`interviewer.vrm`)
**性格**: 硬核、严谨、冰冷、压迫感强

```python
{
    "voice": "zh-CN-YunxiNeural",      # 严肃干练的男声
    "speech_rate": "+10%",              # 语速加快1.1倍
    "pitch_rate": "-10%",               # 音调低沉压抑
    "volume": "+0%"                     # 音量正常
}
```

**适用场景**: 技术深挖、架构设计追问、底层原理拷问

---

### 2️⃣ 资深HR总监 - 李老师 (`interviewer1.vrm`)
**性格**: 温柔、亲切、知性、治愈感

```python
{
    "voice": "zh-CN-XiaoxiaoNeural",    # 温柔知性女声
    "speech_rate": "-15%",              # 语速放慢，极其温柔
    "pitch_rate": "+0%",                # 标准音调
    "volume": "+0%"                     # 音量饱满
}
```

**适用场景**: 行为面试、软实力评估、团队沟通能力考察

---

### 3️⃣ 研发副总裁 - 高总 (`interviewer2.vrm`)
**性格**: 高冷、高管范、商业化视角、审视感

```python
{
    "voice": "zh-CN-XiaoyiNeural",      # 高冷商界女高管
    "speech_rate": "-5%",               # 沉稳、慢条斯理
    "pitch_rate": "-5%",                # 略微低沉
    "volume": "-10%"                    # 音量略低，制造距离感
}
```

**适用场景**: 商业闭环分析、投入产出比质询、全局架构观考察

---

### 4️⃣ 高压测试考官 - 冷酷考官 (`interviewer3.vrm`)
**性格**: 质疑、挑剔、黑脸、攻击性强

```python
{
    "voice": "zh-CN-YunjianNeural",     # 充满激进和情绪波动的男声
    "speech_rate": "+20%",              # 语速极快，不给喘息机会
    "pitch_rate": "+10%",               # 音调偏高，富有挑衅性
    "volume": "+10%"                    # 音量放大，制造压迫感
}
```

**适用场景**: 抗压能力测试、极端质疑、心理素质考察

---

## 🔧 如何调整音色参数

### Edge-TTS 支持的音色列表

查看可用音色（需要安装 edge-tts）:
```bash
pip install edge-tts
edge-tts --list-voices | findstr "zh-CN"
```

### 常用中文音色推荐

| 音色ID | 性别 | 风格 | 适用场景 |
|--------|------|------|----------|
| `zh-CN-YunxiNeural` | 男 | 严肃、干练 | 技术面试官 |
| `zh-CN-YunjianNeural` | 男 | 激进、情绪化 | 高压测试 |
| `zh-CN-XiaoxiaoNeural` | 女 | 温柔、亲切 | HR面试 |
| `zh-CN-XiaoyiNeural` | 女 | 活泼、清晰 | 通用女声 |
| `zh-CN-YunyangNeural` | 男 | 沉稳、专业 | 商务场景 |
| `zh-CN-XiaochenNeural` | 女 | 成熟、稳重 | 高管角色 |

### 参数调节范围

- **speech_rate** (语速): `-50%` ~ `+100%`
  - 负值 = 变慢，正值 = 变快
  - 建议范围: `-20%` ~ `+30%`

- **pitch_rate** (音调): `-50%` ~ `+50%`
  - 负值 = 低沉，正值 = 尖锐
  - 建议范围: `-20%` ~ `+20%`

- **volume** (音量): `-100%` ~ `+100%`
  - 负值 = 降低，正值 = 增大
  - 建议范围: `-20%` ~ `+20%`

---

## 🧪 测试音色配置

运行测试脚本验证所有音色:
```bash
cd interview-backend
python test_tts_voices.py
```

测试脚本会:
1. 依次调用4个面试官的音色配置
2. 生成对应的音频Base64字符串
3. 显示每个音色的详细参数
4. 验证TTS服务是否正常工作

---

## 🐛 常见问题

### Q1: 音频播放失败/无声
**原因**: 
- 网络连接问题（edge-tts需要访问微软API）
- 浏览器安全策略阻止自动播放

**解决**:
```bash
# 检查网络连通性
ping speech.platform.bing.com

# 前端用户需要先与页面交互（点击任意按钮）才能播放音频
```

### Q2: 音色不符合预期
**解决**: 
1. 修改 `tts_service.py` 中的 `interviewer_voices` 字典
2. 参考上方"常用中文音色推荐"表更换音色ID
3. 微调 `speech_rate`、`pitch_rate`、`volume` 参数
4. 重新运行测试脚本验证

### Q3: TTS生成速度慢
**原因**: 网络延迟或微软API响应慢

**优化方案**:
- 考虑切换到阿里云TTS或火山引擎TTS（国内服务器更快）
- 添加音频缓存机制（相同文本不重复生成）

### Q4: 如何切换到阿里云TTS？

当前使用的是 **Microsoft Edge TTS**（免费、无需API Key），如需切换到阿里云TTS：

1. 在 `.env` 文件中配置阿里云凭证:
```env
ALIYUN_ACCESS_KEY_ID=your_access_key
ALIYUN_ACCESS_KEY_SECRET=your_secret_key
```

2. 修改 `tts_service.py`，使用阿里云SDK替换 `edge_tts.Communicate`

---

## 📊 性能监控

### 日志输出示例

后端控制台会显示详细的TTS调用日志:
```
🎤 [TTS] 正在为这段文字合成语音: 你好，我是你的AI面试官...
🎭 [TTS] 使用个性化音色配置:
   ├─ 面试官模型: interviewer1.vrm
   ├─ 音色ID: zh-CN-XiaoxiaoNeural
   ├─ 语速: -15%
   ├─ 音调: +0%
   └─ 音量: +0%
✅ [TTS] 语音合成成功！音频大小: 45.23 KB
💬 [WebSocket] 已发送第 1 轮回复 (文本+音频)
```

### 音频大小估算
- 正常语速下，每100字约生成 30-50 KB 的MP3音频
- Base64编码后体积会增加约 33%

---

## 🚀 未来优化方向

1. **情感标签支持**: 部分TTS引擎支持 `style` 参数（如开心、悲伤、愤怒）
2. **SSML标记语言**: 使用 `<break>`、`<emphasis>` 等标签精确控制停顿和重音
3. **音频缓存**: 对常见问题建立音频缓存，减少重复生成
4. **流式传输**: 使用WebSocket音频流替代Base64，降低延迟
5. **唇形同步增强**: 结合音频频谱数据驱动3D模型口型更精准

---

## 📞 技术支持

如遇问题，请检查:
1. ✅ `requirements.txt` 中已添加 `edge-tts>=6.1.0`
2. ✅ 后端服务已重启并加载最新配置
3. ✅ 前端传入的 `avatarId` 与配置文件中的键名完全一致
4. ✅ 网络连接正常，能访问微软TTS API

---

**最后更新**: 2026-06-16  
**维护者**: 职航科技 AI面试团队
