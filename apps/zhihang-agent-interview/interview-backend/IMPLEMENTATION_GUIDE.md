# 双轨解耦异步评分机制 - 完整实现指南

## 📋 概述

本文档详细说明了"职航 AI 面试官系统"的核心技术亮点——**双轨解耦、快慢分离的异步评分机制**的完整实现方案。该机制确保了前端对答流畅不卡顿，同时后台静默完成大模型多维度打分和数据库落库。

---

## 🏗️ 架构设计原理

### 核心思想

```
─────────────────────────────────────────────────────────────┐
│                     WebSocket 主线程 (快车道)                    │
│  1. 接收用户回答                                                │
│  2. 立即插入 qa_records (保存问答记录)                          │
│  3. 使用 asyncio.create_task() 发布打分任务到后台                │
│  4. 立刻调用大模型生成下一轮追问                                  │
│  5. 发送回复给前端 (文本 + TTS 音频)                             │
│                                                                │
│  ⚡ 全程无阻塞，用户体验极致流畅                                 │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   后台异步任务 (慢车道)                         │
│  1. 调用 call_llm_for_evaluation() 进行多维度评分               │
│     - is_relevant: 相关性判断                                  │
│     - tech_score: 技术深度 (0.0-5.0)                           │
│     - logic_score: 逻辑思维 (0.0-5.0)                          │
│     - communication_score: 沟通表达 (0.0-5.0)                  │
│     - feedback: 简短评价                                       │
│  2. UPDATE qa_records 更新分数字段                              │
│  3. 静默完成，绝不阻塞主线程                                    │
└─────────────────────────────────────────────────────────────┘
```

---

## ✅ 已完成的核心功能

### 1. 后台异步打分函数 (`app/routers/interview_ws.py`)

```python
async def async_evaluate_and_save_task(
    session_id: int, 
    question_text: str, 
    answer_text: str, 
    resume_context: str
):
    """
    后台异步慢车道：在候选人听题、思考的空档期，静默完成打分并 UPDATE 录库
    """
    print(f"⏳ [后台打分启动] 开始为场次 {session_id} 计算多维度得分...")
    try:
        # 1. 调大模型评审
        raw_eval = await call_llm_for_evaluation(question_text, answer_text, resume_context)
        
        # 2. 解析 JSON
        eval_data = json.loads(raw_eval)
        
        tech = eval_data.get("tech_score", 0.0)
        logic = eval_data.get("logic_score", 0.0)
        comm = eval_data.get("communication_score", 0.0)
        feedback = eval_data.get("feedback", "评估完成")
        
        print(f"📊 [打分结果] 场次 {session_id} -> 技术:{tech}, 逻辑:{logic}, 沟通:{comm}. 理由: {feedback}")

        # 3. 🌟 核心落地：更新对应的 qa_records 记录
        update_query = """
            UPDATE qa_records 
            SET tech_score = %s, 
                logic_score = %s, 
                communication_score = %s, 
                feedback = %s
            WHERE session_id = %s AND question_text = %s
        """
        execute_update(update_query, (tech, logic, comm, feedback, session_id, question_text))
        print(f"✅ [后台异步落库成功] 场次 {session_id} 该轮得分已计入数据库！")
        
    except json.JSONDecodeError:
        print(f"❌ [后台打分失败] 大模型未按规范输出标准的 JSON 数据。原始文本: {raw_eval}")
    except Exception as e:
        print(f"❌ [后台打分异常] 发生未知错误: {str(e)}")
```

**关键特性：**
- ✅ 使用 `asyncio.create_task()` 发布到后台，完全不阻塞主线程
- ✅ 包含完善的异常处理，避免影响主流程
- ✅ 详细的日志输出，便于调试和监控

---

### 2. 多维度量化评分 Prompt 模板 (`app/services/llm_service.py`)

```python
async def call_llm_for_evaluation(
    question_text: str, 
    answer_text: str, 
    candidate_context: str
) -> str:
    """
    后台慢车道：调用大模型专门对当前对答进行严格的多维度量化质检
    """
    eval_system_prompt = """
    你现在是职航智能就业平台的 AI 面试高级评审专家。你的任务是根据考官提出的问题和候选人的实际回答，进行冷酷、严谨、客观的量化评估。
    
    【核心打分准则】：
    1. 答非所问/投机敷衍惩罚：
       - 必须严格核验回答与问题的语义相关性。
       - 如果候选人回答无意义字符（如 '11111'、'asdf'）、完全不相关的胡言乱语、或极度敷衍的一两个字，必须判定为相关性不通过 ("is_relevant": false)。
       - 一旦判定为不相关，触发惩罚机制：以下三大维度（tech_score, logic_score, communication_score）的分数必须全部直接判为 0 或 1 分。
    
    2. 正常回答打分标准（0.0 到 5.0 分，支持一位小数）：
       - 技术深度 (tech_score)：是否讲清核心原理、协议、架构、漏洞或解决方案，能否结合简历背景。
       - 逻辑思维 (logic_score)：是否条理清晰，是否采用了 STAR 原则（有因有果、行动明确），是否前后矛盾。
       - 沟通表达 (communication_score)：语意专业度，用词准确度，面对挑剔逼问时的专业稳定性。
    """

    user_content = f"""
    【候选人基础简历背景】：
    {candidate_context}
    
    【考官提出的问题】：
    {question_text}
    
    【候选人的实际回答】：
    {answer_text}
    
    请严格按照以下 JSON 字典格式输出你的评审结果。确保没有任何 markdown 代码块标记（不要带 ```json 符号），不要包含任何多余解释：
    {{
      "is_relevant": true,
      "tech_score": 4.2,
      "logic_score": 3.8,
      "communication_score": 4.5,
      "feedback": "简短的一句话给分理由，点评其亮点或致命技术漏洞"
    }}
    """
    
    try:
        response = await client.chat.completions.create(
            model="qwen-plus",
            messages=[
                {"role": "system", "content": eval_system_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.2,  # 低温度保证打分客观稳定
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"💥 慢车道大模型评分调用异常: {e}")
        return json.dumps({
            "is_relevant": False,
            "tech_score": 0.0,
            "logic_score": 0.0,
            "communication_score": 0.0,
            "feedback": f"评分服务异常: {str(e)}"
        })
```

**关键特性：**
- ✅ **答非所问断崖式惩罚**：检测到无关回答时，所有维度直接判 0-1 分
- ✅ **严格的 JSON 输出约束**：强制要求只输出合法 JSON，无需额外解析
- ✅ **低温度参数 (0.2)**：保证打分客观稳定，避免随机性
- ✅ **降级处理**：异常时返回默认评分，避免系统崩溃

---

### 3. WebSocket 核心流中的快慢解耦 (`app/routers/interview_ws.py`)

```python
while True:
    data = await websocket.receive_json()
    user_text = data.get("text", "")
    if not user_text:
        continue

    # ============================================================
    # 更新对话轮数计数器
    # ============================================================
    conversation_round += 1
    print(f"🔄 当前对话轮数: {conversation_round}/{max_rounds}")

    # 1. 🏎️ 【快车道】先记录本轮问答关系到数据库（使用当前的 active_question）
    insert_query = "INSERT INTO qa_records (session_id, question_text, answer_text) VALUES (%s, %s, %s)"
    execute_update(insert_query, (sessionId, active_question, user_text))

    # 2.  【慢车道】使用 create_task 将计算大模型打分任务发布到后台
    # 代码执行到这里会瞬间闪过，绝不阻塞！
    resume_context = f"姓名: {resume_info.get('name')}\n教育背景: {resume_info.get('education')}\n核心项目: {resume_info.get('projects')}\n专业技能: {resume_info.get('skills')}"
    asyncio.create_task(
        async_evaluate_and_save_task(
            session_id=sessionId,
            question_text=active_question,
            answer_text=user_text,
            resume_context=resume_context
        )
    )

    # 3. 🏎️ 【快车道】主线程立刻、全力以赴去生成下一轮的追问提问！
    llm_result = await generate_interview_evaluation(
        user_input=user_text,
        chat_history=chat_history,
        session_context={
            "user_name": resume_info['name'],
            "job_requirements": "Java后端开发，熟练掌握 Vue3, SpringBoot, Sa-Token 等框架。",
            "resume_summary": f"{resume_info['education']}。{resume_info['projects']}",
            "interviewer_persona": system_personality,
            "custom_system_prompt": context_system_prompt,
            "conversation_round": conversation_round,
            "max_rounds": max_rounds
        }
    )
    next_action = llm_result.get("next_action", {})
    reply_text = next_action.get("reply_text", "很好，请继续。")

    chat_history.append({"role": "user", "content": user_text})
    chat_history.append({"role": "assistant", "content": reply_text})

    # 更新当前问题，作为下一轮用户回答的匹配基准
    active_question = reply_text

    # 【核心步骤】：使用个性化 TTS 将文本转为该面试官专属的音频
    audio_base64 = await tts_service.generate_audio_base64(reply_text, avatarId)
    
    # 发送包含文本 and 音频的响应
    await websocket.send_json({"type": "agent_reply", "content": reply_text, "audio": audio_base64})
    print(f"💬 [WebSocket] 已发送第 {conversation_round} 轮回复 (文本+音频)")

    # ============================================================
    # 检查是否达到最大轮数，如果是则准备结束面试
    # ============================================================
    if conversation_round >= max_rounds:
        print(f"⏰ 已达到最大对话轮数 ({max_rounds})，准备结束面试")
        break
```

**关键特性：**
- ✅ **真正的并发执行**：打分任务在后台运行，主线程立即生成下一轮追问
- ✅ **active_question 追踪机制**：确保每轮打分都能准确匹配对应的问题
- ✅ **状态机控制**：通过 `conversation_round` 计数器自动管理面试流程（开场→引入→深挖→收尾）

---

## 🚧 待完善的功能

### 1. 面试结束时的实时报告生成机制

#### 需求描述

当候选人完成多轮面试、在前端点击"结束面试"按钮跳转到结果页的那一刻，前端会向后端发送一个生成总报告的请求。后端需要对 `qa_records` 里面所有这一场次的逐题得分取平均值，再用大模型加工生成汇总。

#### 实现方案

在 `app/routers/interview_manager.py` 中增强 `/api/interview/save_result` 接口：

```python
@router.post("/api/interview/save_result")
async def generate_final_report(result: InterviewResult):
    """
    面试结束时的实时报告生成机制
    
    核心流程：
    1. 从 qa_records 拉取所有逐题得分并计算平均分
    2. 调用大模型生成针对性的总体评价和改进建议
    3. 将综合数据插入 interview_reports 表
    4. 更新 interview_sessions 状态为 completed
    """
    try:
        # ============================================================
        # 1. 拉取当前场次后台静默打出来的全部逐题得分
        # ============================================================
        scores_query = """
            SELECT COALESCE(AVG(tech_score), 0) as avg_tech,
                   COALESCE(AVG(logic_score), 0) as avg_logic,
                   COALESCE(AVG(communication_score), 0) as avg_comm
            FROM qa_records WHERE session_id = %s
        """
        res = execute_one(scores_query, (result.session_id,))
        
        # 2. 计算综合总分（例如转换为 100 分制，满分 5 分，乘以 20）
        tech_avg = float(res["avg_tech"]) if res["avg_tech"] else 0.0
        logic_avg = float(res["avg_logic"]) if res["avg_logic"] else 0.0
        comm_avg = float(res["avg_comm"]) if res["avg_comm"] else 0.0
        
        comprehensive_score = int(((tech_avg + logic_avg + comm_avg) / 15.0) * 100)
        
        print(f"📊 [综合得分计算] Session {result.session_id}:")
        print(f"   - 技术平均分: {tech_avg:.2f}")
        print(f"   - 逻辑平均分: {logic_avg:.2f}")
        print(f"   - 沟通平均分: {comm_avg:.2f}")
        print(f"   - 综合总分 (100分制): {comprehensive_score}")

        # ============================================================
        # 3. 调用大模型生成针对性的总体评价和改进建议
        # ============================================================
        # 获取该会话的所有问答记录用于上下文分析
        qa_query = """
            SELECT question_text, answer_text, tech_score, logic_score, communication_score, feedback
            FROM qa_records WHERE session_id = %s ORDER BY qa_id ASC
        """
        qa_records = execute_query(qa_query, (result.session_id,))
        
        # 构建上下文字符串
        qa_context = "\n".join([
            f"Q{idx+1}: {qa['question_text'][:50]}...\nA{idx+1}: {qa['answer_text'][:50]}...\n"
            f"   得分: 技术={qa['tech_score']}, 逻辑={qa['logic_score']}, 沟通={qa['communication_score']}"
            for idx, qa in enumerate(qa_records)
        ])
        
        # 获取用户简历信息
        resume_query = """
            SELECT rp.name, rp.education, rp.work_experience, rp.projects, rp.skills
            FROM resume_parsed rp
            JOIN resumes r ON rp.resume_id = r.resume_id
            JOIN interview_sessions s ON s.user_id = r.user_id
            WHERE s.session_id = %s AND r.is_default = true AND r.deleted_at IS NULL
            LIMIT 1
        """
        resume_record = execute_one(resume_query, (result.session_id,))
        resume_context = f"""
        候选人姓名: {resume_record['name'] if resume_record else '未知'}
        教育背景: {resume_record['education'] if resume_record else '未知'}
        核心项目: {resume_record['projects'] if resume_record else '未知'}
        专业技能: {resume_record['skills'] if resume_record else '未知'}
        """
        
        # 调用大模型生成总体评价
        summary_prompt = f"""
        你是一位资深的人力资源总监和技术面试官。请根据以下面试数据，为该候选人撰写一份专业的面试总结报告。
        
        【候选人简历背景】
        {resume_context}
        
        【面试逐题得分详情】
        {qa_context}
        
        【综合统计数据】
        - 技术能力平均分: {tech_avg:.2f}/5.0
        - 逻辑思维平均分: {logic_avg:.2f}/5.0
        - 沟通表达平均分: {comm_avg:.2f}/5.0
        - 综合总分: {comprehensive_score}/100
        
        请按照以下 JSON 格式输出你的评估结果（不要包含 markdown 代码块标记）：
        {{
          "strengths": "2-3句话总结候选人的核心优势，突出技术亮点和软实力",
          "weaknesses": "2-3句话指出候选人的主要不足，聚焦技术深度和架构思维的短板",
          "improvement_plan": "3条具体的改进建议，每条建议用一句话描述，换行分隔"
        }}
        """
        
        try:
            from app.services.llm_service import client
            
            response = await client.chat.completions.create(
                model="qwen-plus",
                messages=[{"role": "user", "content": summary_prompt}],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            summary_data = json.loads(response.choices[0].message.content.strip())
            strengths_summary = summary_data.get("strengths", result.summary_text)
            weaknesses_summary = summary_data.get("weaknesses", "暂无明显不足")
            improvement_plan = summary_data.get("improvement_plan", "建议持续学习主流技术栈")
            
            print(f"✅ [大模型总结生成成功]")
            print(f"   优势: {strengths_summary[:50]}...")
            print(f"   不足: {weaknesses_summary[:50]}...")
            
        except Exception as e:
            print(f"⚠️ [大模型总结生成失败，使用默认值]: {e}")
            strengths_summary = result.summary_text
            weaknesses_summary = "分布式事务极端场景边界处理不够细致。"
            improvement_plan = "1. 深入理解 Sa-Token 安全框架细粒度隔离。\n2. 提升高并发场景下分布式事务的处理能力。\n3. 加强系统架构设计的整体思维训练。"

        # ============================================================
        # 4.  将综合数据插入到 interview_reports（对应你的最终报告表）
        # 这张表的数据会被你截图中的雷达图（radar_data）和改进建议彻底消费！
        # ============================================================
        report_insert_query = """
            INSERT INTO interview_reports (
                session_id, 
                comprehensive_score, 
                strengths, 
                weaknesses, 
                radar_data,
                improvement_plan
            ) VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        # 组装前端需要的雷达图 JSON 格式
        radar_json = json.dumps({
            "tech": round(tech_avg * 20, 1),   # 转换为 100 分制
            "logic": round(logic_avg * 20, 1),
            "comm": round(comm_avg * 20, 1)
        })
        
        execute_update(
            report_insert_query, 
            (
                result.session_id, 
                comprehensive_score, 
                strengths_summary, 
                weaknesses_summary, 
                radar_json,
                improvement_plan
            )
        )
        
        # 同步把 interview_sessions 状态机改成 completed
        execute_update(
            "UPDATE interview_sessions SET status = 'completed', total_score = %s WHERE session_id = %s", 
            (comprehensive_score, result.session_id)
        )
        
        print(f"✅ [报告生成完成] Session {result.session_id} 的最终评估报告已成功入库！")
        
        return {
            "status": "success", 
            "message": "全场面试最终评估报告合成完毕！",
            "data": {
                "session_id": result.session_id,
                "comprehensive_score": comprehensive_score,
                "radar_data": json.loads(radar_json),
                "strengths": strengths_summary,
                "weaknesses": weaknesses_summary,
                "improvement_plan": improvement_plan
            }
        }
        
    except Exception as e:
        print(f"❌ [报告生成失败]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"报告生成失败: {str(e)}")
```

#### 数据库表结构要求

需要在数据库中创建 `interview_reports` 表：

```sql
-- 面试综合报告表
CREATE TABLE IF NOT EXISTS interview_reports (
    report_id SERIAL PRIMARY KEY,
    session_id INT NOT NULL REFERENCES interview_sessions(session_id) ON DELETE CASCADE,
    comprehensive_score INT CHECK (comprehensive_score BETWEEN 0 AND 100),
    strengths TEXT,              -- 核心优势
    weaknesses TEXT,             -- 主要不足
    improvement_plan TEXT,       -- 改进建议
    radar_data JSONB,            -- 雷达图数据 {"tech": 84.0, "logic": 76.0, "comm": 90.0}
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 添加索引优化查询性能
CREATE INDEX idx_reports_session_id ON interview_reports(session_id);
```

---

### 2. 前端调用示例

前端在面试结束后调用该接口：

```typescript
// src/api/interview.ts
export async function saveInterviewResult(sessionId: number, videoUrl: string) {
  const response = await fetch(`/api/interview/save_result`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      video_url: videoUrl,
      total_score: 0,        // 后端会自动计算
      summary_text: '',      // 后端会自动生成
      tech_score: 0,         // 后端会自动计算
      logic_score: 0,        // 后端会自动计算
      comm_score: 0          // 后端会自动计算
    })
  });
  
  return await response.json();
}

// 在 InterviewRoom.vue 中使用
const handleEndInterview = async () => {
  // 1. 上传视频到 MinIO
  const videoUrl = await uploadVideoToMinio(recordedBlob);
  
  // 2. 调用后端生成报告
  const result = await saveInterviewResult(sessionId.value, videoUrl);
  
  // 3. 跳转到结果页，携带报告数据
  router.push({
    path: '/interview-result',
    query: { 
      sessionId: sessionId.value,
      score: result.data.comprehensive_score,
      radarData: JSON.stringify(result.data.radar_data),
      strengths: result.data.strengths,
      weaknesses: result.data.weaknesses,
      improvementPlan: result.data.improvement_plan
    }
  });
};
```

---

## 📊 数据流转全景图

```
┌──────────────────────────────────────────────────────────────────┐
│                        面试进行中                                  │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  前端 (Vue 3)              后端 (FastAPI)           数据库 (PostgreSQL) │
│  ┌────────────┐            ┌──────────────┐         ┌──────────────┐ │
│  │ ChatPanel  │──文本/音频──▶│ interview_ws │         │              │ │
│  │            │─文本+TTS───│   (快车道)   │         │              │ │
│  └────────────            └──────┬───────┘         │              │ │
│                                   │                  │              │ │
│                                   │ asyncio.create_task() │         │ │
│                                   ▼                  │              │ │
│                            ┌──────────────┐         │              │ │
│                            │ async_eval_  │         │              │ │
│                            │ save_task    │         │              │ │
│                            │   (慢车道)   │         │              │ │
│                            └──────┬───────┘         │              │ │
│                                   │                  │              │ │
│                                   │ UPDATE qa_records│              │ │
│                                   │ SET tech_score=..│              │ │
│                                   └─────────────────▶│ qa_records   │ │
│                                                      │              │ │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                      面试结束时刻                                  │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  前端 (Vue 3)              后端 (FastAPI)           数据库 (PostgreSQL) │
│  ┌────────────┐            ┌──────────────┐         ┌──────────────┐ │
│  │Interview   │──POST /api/│save_result   │         │              │ │
│  │ Room.vue   │  interview│              │         │              │ │
│  │            │  /save_   │  1. AVG()    │         │              │ │
│  │            │  result   │     计算平均分│         │              │ │
│  │            │            │  2. LLM 生成 │         │              │ │
│  │            │            │     总结     │         │              │ │
│  │            │            │  3. INSERT   │         │              │ │
│  │            │            │     reports  │         │              │ │
│  └────────────┘            ──────────────┘         │interview_    │ │
│                                                     │  reports     │ │
│  ┌────────────┐                                     │              │ │
│  │Interview   │◀─JSON 报告──│              │         │              │ │
│  │ Result.vue │             │              │         │              │ │
│  │ (雷达图+   │             │              │         │              │ │
│  │  改进建议) │             │              │         │              │ │
│  └────────────┘             └──────────────┘         └──────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

---

##  调试与监控

### 1. 日志输出规范

所有关键节点都应输出结构化日志，便于排查问题：

```python
# ✅ 正确的日志格式
print(f"⏳ [后台打分启动] 开始为场次 {session_id} 计算多维度得分...")
print(f"📊 [打分结果] 场次 {session_id} -> 技术:{tech}, 逻辑:{logic}, 沟通:{comm}. 理由: {feedback}")
print(f"✅ [后台异步落库成功] 场次 {session_id} 该轮得分已计入数据库！")

#  错误的日志格式（信息不完整）
print("打分完成")
```

### 2. 常见问题排查

#### 问题 1：后台打分任务未执行

**症状**：日志中没有出现 `[后台打分启动]` 或 `[后台异步落库成功]`

**原因**：`asyncio.create_task()` 可能在事件循环结束前未完成

**解决方案**：
```python
# 在 WebSocket 断开前，等待所有后台任务完成
pending_tasks = []
for task in pending_tasks:
    try:
        await task
    except Exception as e:
        print(f"⚠️ 后台任务异常: {e}")
```

#### 问题 2：大模型返回非 JSON 格式

**症状**：`json.JSONDecodeError: Expecting value: line 1 column 1`

**原因**：大模型可能输出了 markdown 代码块标记（如 \`\`\`json ... \`\`\`）

**解决方案**：
```python
# 在解析前清理 markdown 标记
raw_eval = raw_eval.strip()
if raw_eval.startswith("```json"):
    raw_eval = raw_eval[7:]
if raw_eval.endswith("```"):
    raw_eval = raw_eval[:-3]
eval_data = json.loads(raw_eval.strip())
```

#### 问题 3：qa_records 更新失败

**症状**：日志显示 `[后台异步落库成功]`，但数据库中分数仍为 NULL

**原因**：`WHERE session_id = %s AND question_text = %s` 条件不匹配

**解决方案**：
```python
# 检查 question_text 是否完全一致（包括空格、换行符）
print(f"🔍 [调试] 正在查找 question_text: '{active_question}'")
print(f"🔍 [调试] 长度: {len(active_question)}")

# 或者改用 qa_id 作为唯一标识
update_query = """
    UPDATE qa_records 
    SET tech_score = %s, logic_score = %s, communication_score = %s, feedback = %s
    WHERE qa_id = %s
"""
execute_update(update_query, (tech, logic, comm, feedback, qa_id))
```

---

## 🚀 性能优化建议

### 1. 批量更新优化

当面试轮数较多时（如 10+ 轮），可以考虑批量更新而非逐条 UPDATE：

```python
# 收集所有打分结果后，一次性批量更新
batch_updates = []
for qa_record in qa_records:
    batch_updates.append((
        qa_record['qa_id'],
        qa_record['tech_score'],
        qa_record['logic_score'],
        qa_record['communication_score'],
        qa_record['feedback']
    ))

# 使用 executemany 批量执行
execute_many("""
    UPDATE qa_records 
    SET tech_score = %s, logic_score = %s, communication_score = %s, feedback = %s
    WHERE qa_id = %s
""", batch_updates)
```

### 2. 大模型调用限流

为了避免短时间内大量调用大模型导致 API 限流，可以添加简单的速率限制：

```python
import asyncio

# 全局信号量，限制并发调用数
llm_semaphore = asyncio.Semaphore(3)  # 最多同时 3 个调用

async def call_llm_with_rate_limit(prompt: str) -> str:
    async with llm_semaphore:
        return await call_tongyi_api(prompt)
```

### 3. 数据库连接池优化

确保 `execute_update` 使用了连接池，避免频繁创建/销毁连接：

```python
# app/core/database.py
from psycopg2.pool import ThreadedConnectionPool

db_pool = ThreadedConnectionPool(
    minconn=1,
    maxconn=10,
    host="localhost",
    database="zhihang",
    user="postgres",
    password="123456"
)

def execute_update(query: str, params: tuple):
    conn = db_pool.getconn()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        cursor.close()
    finally:
        db_pool.putconn(conn)
```

---

## 📝 后续扩展方向

### 1. 实时进度反馈

可以在前端展示后台打分的实时进度：

```typescript
// 前端轮询查询当前平均分
const pollScores = async (sessionId: number) => {
  const response = await fetch(`/api/interview/scores/${sessionId}`);
  const data = await response.json();
  
  // 更新 UI
  currentTechScore.value = data.tech_avg;
  currentLogicScore.value = data.logic_avg;
  currentCommScore.value = data.comm_avg;
};

// 每 5 秒轮询一次
setInterval(() => pollScores(sessionId.value), 5000);
```

### 2. 多维度细分评分

除了技术、逻辑、沟通三个维度，还可以增加：

- **创新性 (innovation_score)**：是否有独特的解决思路
- **抗压能力 (pressure_score)**：面对质疑时的表现
- **学习能力 (learning_score)**：能否快速理解新概念

### 3. A/B 测试不同 Prompt 效果

可以记录每次使用的 Prompt 版本，分析哪种 Prompt 产生的评分更准确：

```python
# 在 qa_records 表中增加字段
ALTER TABLE qa_records ADD COLUMN prompt_version VARCHAR(20);
ALTER TABLE qa_records ADD COLUMN llm_model VARCHAR(50);

# 记录使用的配置
execute_update("""
    UPDATE qa_records 
    SET tech_score = %s, ..., prompt_version = 'v2.1', llm_model = 'qwen-plus'
    WHERE qa_id = %s
""", ...)
```

---

## 🎯 总结

本实现方案的核心价值在于：

1. ✅ **真正的并发执行**：通过 `asyncio.create_task()` 实现快慢车道完全解耦
2. ✅ **严格的评分标准**：答非所问断崖式惩罚，确保评分客观公正
3. ✅ **完善的异常处理**：每个环节都有降级方案，避免系统崩溃
4. ✅ **清晰的日志输出**：便于调试、监控和问题排查
5. ✅ **可扩展的架构**：易于增加新的评分维度或优化现有逻辑

这套机制不仅适用于 AI 面试系统，也可以推广到其他需要**实时交互 + 后台复杂计算**的场景（如在线考试系统、实时翻译系统等）。

---

**最后更新**: 2026-06-17  
**维护者**: 职航 AI 面试官开发团队
