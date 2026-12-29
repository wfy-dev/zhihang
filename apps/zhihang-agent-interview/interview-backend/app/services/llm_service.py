import json
import os
from openai import AsyncOpenAI

# 初始化大模型客户端（从环境变量读取 API Key）
api_key = os.getenv("DASHSCOPE_API_KEY", "").strip()

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

async def test_llm_connection():
    """
    一个独立的函数，用于在启动时测试与通义千问的连接。
    """
    print("\n--- 正在执行通义大模型连接测试 ---")
    if not api_key or api_key == "你的通义千问API_KEY":
         print("[WARN] 未配置有效的 DASHSCOPE_API_KEY 环境变量。")
        
    try:
        response = await client.chat.completions.create(
            model="qwen-plus",
            messages=[{'role': 'user', 'content': '你是否在线？请只回答“在线”'}],
        )
        if response.choices and response.choices[0].message.content:
            print(f"[OK] 通义大模型连接成功！模型回复: {response.choices[0].message.content}")
        else:
            print("[ERROR] 通义大模型连接测试失败，但未引发异常。响应内容为空。")
    except Exception as e:
        print(f"[ERROR] 通义大模型连接测试失败，发生致命错误: {e}")
        print("   请重点检查：")
        print("   1. API Key 是否拼写错误，或者包含非 ASCII 字符？")
        print("   2. 服务器网络是否可以访问 dashscope.aliyuncs.com？")
        print("   3. API Key 是否已欠费或失效？")
    print("--- 大模型连接测试结束 ---\n")

async def generate_interview_evaluation(user_input: str, chat_history: list, session_context: dict) -> dict:
    """
    根据求职者回答，调用大模型生成评分、STAR分析和下一步追问
    
    Args:
        user_input: 用户的输入文本
        chat_history: 聊天历史记录
        session_context: 会话上下文，包含用户信息、岗位要求、简历摘要、面试官人设等
                       如果提供了 'custom_system_prompt'，则优先使用该自定义系统提示词
    """
    json_format_instruction = """
==================================================
【输出格式约束】
你必须且只能返回一个合法的 JSON 格式字符串，绝对不要输出任何其他解释性文字！格式如下：
{
  "evaluation": {
    "score": 5,
    "star_analysis": "<分析候选人回答质量>",
    "feedback": "<面试官视角的内部评价>"
  },
  "next_action": {
    "is_followup": true,
    "is_finished": false,
    "reply_text": "<你要对候选人说的话，如果是结束面试，请在说结束语的同时将 is_finished 设置为 true>"
  }
}
"""

    custom_system_prompt = session_context.get('custom_system_prompt')
    
    if custom_system_prompt:
        # 使用自定义的系统提示词（已包含性格人设和简历背景，由 interview_ws 组装）
        system_prompt = custom_system_prompt + "\n" + json_format_instruction
        print(f"✅ 使用自定义系统提示词（性格+简历融合版，依赖大模型自我隐式判断面试阶段）")
    else:
        # 使用默认的系统提示词模板
        system_prompt = f"""你是一位世界五百强企业的资深技术面试官。你精通【行为锚定评分法(BARS)】和【STAR面试法】。
现在正在面试候选人（{session_context.get('user_name', '候选人')}）。

【当前岗位要求】
{session_context.get('job_requirements', '暂无详细要求')}

【候选人履历摘要】
{session_context.get('resume_summary', '暂无简历信息')}

【你的面试官人设】
{session_context.get('interviewer_persona', '你是一个严谨、专业的面试官。')}

【你的工作流】
1. 倾听回答：分析候选人刚刚的回答。
2. 提取STAR：拆解其回答中的 Situation(情境)、Task(任务)、Action(行动)、Result(结果)。
3. 严格打分：根据行为锚定标准给出 1-5 分的评价。
4. 决定下一步（追问还是推进）：
   - 如果评分 <= 3，且 STAR 中缺失了具体的"行动(A)"或"结果(R)"，你必须生成一个【追问】，逼问细节。
   - 如果评分 >= 4，或者同一个问题已经追问了2次，你必须生成一个【全新的问题】，考察下一个能力维度。
""" + "\n" + json_format_instruction
        print(f"✅ 使用默认系统提示词模板")

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(chat_history)
    messages.append({"role": "user", "content": user_input})

    try:
        print(f"[INFO] 正在调用通义大模型处理消息: {user_input[:50]}...")
        response = await client.chat.completions.create(
            model="qwen-plus",
            messages=messages,
            response_format={"type": "json_object"}
        )

        result_text = response.choices[0].message.content
        print(f"[OK] 模型响应成功: {result_text[:100]}...")
        result_json = json.loads(result_text)
        return result_json

    except Exception as e:
        print(f"[ERROR] 大模型调用或 JSON 解析失败: {e}")
        return {
            "evaluation": {"score": 3, "star_analysis": "解析失败", "feedback": "系统错误"},
            "next_action": {"is_followup": False, "reply_text": "不好意思，刚才网络信号不太好，你能重复一下刚才说的吗？"}
        }

async def call_llm_for_evaluation(question_text: str, answer_text: str, candidate_context: str) -> str:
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
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[ERROR] 慢车道大模型评分调用异常: {e}")
        return json.dumps({
            "is_relevant": False,
            "tech_score": 0.0,
            "logic_score": 0.0,
            "communication_score": 0.0,
            "feedback": f"评分服务异常: {str(e)}"
        })

async def generate_interview_report_summary(qa_records: list) -> dict:
    """
    根据全部对话历史，动态生成千人千面的综合诊断评价和针对性优化路径
    """
    if not qa_records:
        return {
            "summary_text": "该候选人在面试过程中未提供足够的回答记录，暂无系统诊断评价。",
            "improvement_plan": "1. 补充完成多轮技术对答，以便系统能够为您量身定制后续的学习与技能提升计划。"
        }
    
    qa_formatted_text = ""
    for idx, r in enumerate(qa_records):
        question = r.get("question_text", "").strip()
        answer = r.get("answer_text", "").strip() if r.get("answer_text") else "未回答"
        feedback = r.get("feedback", "").strip() if r.get("feedback") else "暂无打分理由"
        qa_formatted_text += f"第 {idx+1} 轮:\n问题: {question}\n回答: {answer}\n打分反馈: {feedback}\n\n"
        
    system_prompt = """你是一位职航智能就业平台的 AI 面试高级评审专家及职业规划导师。
请根据提供的面试对话历史，为候选人生成一份【综合诊断评价】和2条具体的【针对性优化路径与学习计划】。

【生成要求】：
1. 综合诊断评价（summary_text）：字数在100字以内，客观总结其技术栈长处与不足。
2. 针对性优化路径（improvement_plan）：提供2条以上的具体后续学习或提升建议，每条建议必须以数字序号（如 "1. "）开头，每条建议单独成行，用换行符 "\\n" 分隔。
3. 🚨 【重要文本输出规范】：
   在生成【针对性优化路径与学习计划】和【综合诊断评价】的文本时，切勿使用任何可能引发前端解析冲突或看起来不规范的纯代码级占位符（如包含 ${} 或方括号的 ${product_id}、[产品ID] 等）。
   请直接将其平替写成人类可读的具体范例或斜杠占位符。
   例如：严禁输出 '如$hw${product_id}${device_id}' 或 '如$hw[产品ID][设备ID]'，必须平替输出为具体的范本格式，如 '如 $hw/productId/deviceId' 或 '如 $hw/123456/esp32_01'。

你必须且只能返回一个合法的 JSON 格式字符串，绝对不要输出任何其他解释性文字！格式如下：
{
  "summary_text": "<100字以内的综合诊断评价>",
  "improvement_plan": "<建议1\\n建议2>"
}
"""
    
    try:
        response = await client.chat.completions.create(
            model="qwen-plus",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"以下是该候选人的面试表现记录：\n\n{qa_formatted_text}"}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        result_text = response.choices[0].message.content.strip()
        print(f"[INFO] 报告大模型生成结果: {result_text}")
        result_json = json.loads(result_text)
        return {
            "summary_text": result_json.get("summary_text", "候选人在面试中展现了基本的能力，但在复杂场景下的设计和高并发处理方面仍有提升空间。"),
            "improvement_plan": result_json.get("improvement_plan", "1. 深入学习并应用高并发、分布式场景下的主流解决方案。\n2. 加强数据一致性保障机制的实践与掌握。")
        }
    except Exception as e:
        print(f"[ERROR] 生成报告大模型调用异常: {e}")
        return {
            "summary_text": "结合会话表现，候选人在面试过程中展现了基本的能力，但在复杂场景下的设计和高并发处理方面仍有提升空间。",
            "improvement_plan": "1. 深入学习并应用高并发、分布式场景下的主流解决方案（如 Sa-Token 的细粒度鉴权与越权拦截）。\n2. 加强分布式事务及数据一致性保障机制（如 TCC、Seata）的实践与掌握。"
        }

