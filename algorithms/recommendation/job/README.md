# 岗位推荐引擎（job）

## 基本信息
- **负责人**：lqz
- **目标**：实现岗位推荐全链路（多路召回 → 粗排 → 精排 → 重排 → 匹配度解释）
- **开发状态**：✅ 第五期已完成，全链路跑通
- **技术栈**：Python + NumPy + LightGBM + PyTorch + FastAPI

## 文件说明

| 文件 | 说明 |
|------|------|
| `recall/` | 第一期 — 4路召回（内容/协同/热度/向量） |
| `ranking/rule_rank.py` | 规则排序：6维度加权 + 同公司去重 + 发布时间奖励 |
| `ranking/data_generator.py` | 合成训练数据生成器（50000条，3类标签） |
| `ranking/lgb_rank.py` | **粗排**—LightGBM 模型，~300 → ~200 候选 |
| `ranking/deepfm_rank.py` | **精排**—DeepFM 模型，~200 → TOP 20 |
| `ranking/re_rank.py` | **重排**—MMR 多样性打散，公司/类型去重 |
| `ranking/match_explain.py` | **解释**—四维度匹配评分 + 自然语言推荐理由 |
| `embedding/` | TF-IDF 向量生成器 |
| `models/` | 已训练的模型文件（lgb + deepfm + tfidf） |
| `pipeline.py` | 完整流程入口：召回 → 粗排 → 精排 → 重排 → 解释 |
| `server.py` | FastAPI 服务，提供推荐接口 |
| `mock_data.py` | 模拟数据（500个岗位，50+公司，30种模板） |
| `requirements.txt` | Python 依赖 |
| `.env.example` | 环境变量模板 |

## 完整链路

```
全量岗位 (500)
    ↓
[1. 召回] 4路召回融合 → ~300 个候选
    ↓
[2. 粗排] LightGBM → ~200 个候选
    ↓
[3. 精排] DeepFM → TOP 20
    ↓
[4. 重排] MMR 多样性打散，同公司≤2、同类型≤3
    ↓
[5. 解释] 匹配度计算 + 推荐理由生成
    ↓
    返回 TOP 20（含 match_score + match_summary）
```

### 粗排（LightGBM）
- 输入：~300 个候选，快速筛掉明显不匹配的
- 输出：~200 个候选，供精排使用
- 3分类模型（忽略/点击/投递），7维特征
- 模型不存在时自动回退到规则排序

### 精排（DeepFM）
- 输入：~200 个候选，精细计算排序分
- 输出：TOP 20 个岗位
- FM 二阶交叉特征 + DNN 全连接层
- 模型不存在时自动回退到规则排序

### 重排（MMR 多样性）
- **算法**：MMR = λ·Relevance - (1-λ)·max(Similarity to Selected)
- **硬约束**：同一公司 ≤ 2 个岗位、同一岗位类型 ≤ 3 个
- **多样性维度**：公司 > 岗位类型 > 城市
- **参数**：λ=0.65（相关性权重），可通过接口调参

### 匹配度解释
- **四维度评分**：技能(40%) + 学历(20%) + 城市(20%) + 薪资(20%)
- **输出**：每个岗位 0-100% 匹配度 + 一句话推荐评语
- **详情**：已匹配技能列表、缺失技能建议、亮点与差距分析

### 运行方式

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 完整测试（召回→粗排→精排→重排→解释）
python pipeline.py

# 3. 启动 FastAPI 服务
python server.py
# 浏览器打开 http://localhost:5000/docs
```

### 接口调用

`POST /recommend`
```json
{
  "user_id": "user_001",
  "user_skills": ["Python", "Java", "Spring Boot"],
  "user_education": "本科",
  "user_city": "北京",
  "user_salary_expect": 20
}
```

响应新增字段：
```json
{
  "candidates": [{
    "match_score": 85,
    "match_summary": "🏆 强烈推荐！该岗位与您的背景高度契合",
    "match_skill_score": 75.0,
    "match_edu_score": 100.0,
    "match_city_score": 100.0,
    "match_salary_score": 80.0,
    "match_skills": ["Python", "MySQL", "Docker"],
    "match_missing": ["Kubernetes"],
    "match_highlights": ["技能高度匹配...", "学历完全符合要求", ...],
    "match_gaps": ["建议提升：Kubernetes", ...]
  }]
}
```

## 开发进度

| 期次 | 内容 | 状态 |
|------|------|------|
| 第一期 | 多路召回（内容/协同/热度/向量） | ✅ 已完成 |
| 第二期 | 粗排 + 精排（LightGBM + DeepFM） | ✅ 已完成 |
| 第三期 | 重排模块（MMR多样性、去重、打散） | ✅ 已完成 |
| 第四期 | 匹配度计算 + 推荐解释生成 | ✅ 已完成 |

## 验收标准

| 指标 | 要求 | 状态 |
|------|------|------|
| 全链路跑通 | 召回→粗排→精排→重排→解释 | ✅ |
| 同公司上限 | ≤ 2 个 | ✅ |
| 同类型上限 | ≤ 3 个 | ✅ |
| 匹配度分数 | 每个岗位 0-100% | ✅ |
| 推荐理由 | 每个岗位附带一句话评语 | ✅ |
