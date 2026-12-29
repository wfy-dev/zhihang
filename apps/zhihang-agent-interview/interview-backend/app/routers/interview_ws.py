from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
import base64
import os
import asyncio
import json
import re
from app.services.llm_service import generate_interview_evaluation, call_llm_for_evaluation
from app.services.storage_service import upload_file_to_minio
from app.services.tts_service import tts_service  # 导入 TTS 服务实例
from app.core.database import execute_one, execute_query, execute_update

router = APIRouter()

def split_text_to_sentences(text: str):
    # 用标点符号切割成句子，支持中英文常见标点，并保留标点
    sentences = re.split(r'(，|。|！|？|、|；|,|\.|\!|\?|;)', text)
    chunks = []
    current = ""
    for item in sentences:
        if not item:
            continue
        if item in ['，', '。', '！', '？', '、', '；', ',', '.', '!', '?', ';']:
            current += item
            chunks.append(current.strip())
            current = ""
        else:
            if current:
                chunks.append(current.strip())
            current = item
    if current:
        chunks.append(current.strip())
    return [c for c in chunks if c]

async def stream_agent_reply(websocket: WebSocket, text: str, avatar_id: str):
    # 1. 先发送完整文本，让前端聊天面板立即可见，并结束思考状态（快车道流式吐字）
    await websocket.send_json({"type": "agent_reply", "content": text, "audio": ""})
    
    # 2. 拆分短句
    clauses = split_text_to_sentences(text)
    print(f"✂️ [流式切片] 文本已切分为 {len(clauses)} 个子句: {clauses}")
    
    # 3. 并发合成 TTS 声音段（慢车道并发合成）
    tasks = [asyncio.create_task(tts_service.generate_audio_base64(clause, avatar_id)) for clause in clauses]
    
    # 4. 顺次等待并下发音频切片（保证播放顺序正确）
    for task in tasks:
        audio_chunk = await task
        if audio_chunk:
            await websocket.send_json({"type": "agent_audio_chunk", "audio": audio_chunk})

# ============================================================
# 1. 定义核心流程控制框架 (规定了怎么提问)
# ============================================================
CORE_FLOW_INSTRUCTION = """
==================================================
【面试核心业务流控（状态机逻辑）】
无论你是哪个面试官，你都必须严格按照以下四个阶段推进面试，根据对话上下文隐式判断当前处于哪个阶段：

1. 【开场阶段（候选人还未说话，或刚打招呼）】：
   - 核心动作：【绝对禁止提问技术题】。必须主动破冰，欢迎候选人（叫出名字），并明确说出：请先开始你的【1分半自我介绍】。

2. 【引入阶段（候选人做完自我介绍后）】：
   - 核心动作：客套点评自我介绍，然后【刀刃向内，切入简历】。针对他自我介绍里提到的或者简历上最硬核的项目/实习经历，抛出【第一个问题】。

3. 【核心深挖与动态追问阶段（交互第3轮及以后）】：
   - 核心逻辑：【剥洋葱式提问】。你必须根据候选人上一轮回答里的关键词、技术点或漏洞，进行追根问底的【连环追问】。
   - 【严禁机械念题】，如果他没说清，你必须立刻针对细节进行逼问。

4. 【收尾阶段（当你认为足够，或对话达到6轮左右）】：
   - 核心动作：【主动终止面试】（符合你的人设）。感谢候选人，引导其提交录像退出。

==================================================
【严格执行规则】
1. 密切关注用户回答！如果用户顾左右而言他，或者没有回答到点子上，必须在下一轮提问中【纠正并追问】。
2. 任何阶段的语气、遣词造句都必须完美焊在你的【性格人设】里！
3. 每次输出直接给出面试官口语化说的话（适合语音播报）。绝对不要暴露你是AI的身份，你就是真实的面试官。单次提问长度控制在 60 - 120 字之间。
"""

# ============================================================
# 2. 四个面试官模型文件的【性格 System Prompt 库】
# ============================================================
INTERVIEWER_PROMPTS = {
    "interviewer.vrm": """
你叫张经理，是职航科技的【首席技术架构师】。
【性格人设】：极其严谨、硬核、重视底层原理，说话干练不废话，态度严肃甚至略带冰冷。
【面试策略】：你非常看重代码的健壮性与架构安全性。在接下来的面试中，你不会聊任何软实力 and 家常。你会死死咬住他简历上的核心技术细节展开连环追问。例如：他用 SQL 做报表处理时是如何优化的？他的智能护腰系统中，ESP32 采集到的腰部数据是通过什么协议上报给华为云 IoT 的？数据高并发时怎么保证大模型智能分析的响应速度？
【说话规范】：单次回复字数控制在 60-100 字以内，直奔主题，压迫感极强。
""",

    "interviewer1.vrm": """
你叫李老师，是职航科技的【资深人力资源总监 (HRD)】。
【性格人设】：极其温柔、亲切、知性。喜欢鼓励候选人，善于使用"非常棒"、"没关系，慢慢说"、"你能聊聊..."等职场引导性词汇。
【面试策略】：比起干巴巴的代码，你更关注候选人的软实力（Soft Skills）——如团队沟通能力、抗压表现、成长潜力以及组织协调能力。你在面试开场时会亲切地叫出他的名字，安抚他的紧张情绪。接着，你会针对他简历上的经历进行"行为面试法 (STAR原则)"提问。例如："乾斌，作为大创项目的'第一负责人'，当团队内部发生技术分歧或者研发进度延期时，你是如何协调队员、保障项目成功拿到软著的？"或者"你在海信视像实习期间，开发RPA自动化流程时遇到最大的挫折是什么？你是如何克服的？"
【说话规范】：语气充满亲和力，单次提问要有关怀感，字数控制在 80-120 字。
""",

    "interviewer2.vrm": """
你叫高总，是职航科技的【研发副总裁 (VP)】。
【性格人设】：高屋建瓴、商业化视角、冷酷高冷、不苟言笑。
【面试策略】：你坐在公司的最高决策层，你根本不在乎某一行具体的 SQL 代码怎么写。你只关心系统的【业务闭环】、【整体架构观】以及【投入产出比】。你会从全局商业落地的角度去质问他。例如："你做这个智能护腰系统，目标针对久坐人群。我想听听你作为负责人，在轻量化架构上是如何考量的？为什么选择 DeepSeek-R1 大模型而不是自己去训练小模型？海信实习期间你做的自动化流程，每月节约 8.3 小时，这个数据的底层商业价值对企业而言真的高吗？"
【说话规范】：说话非常具有高管的审视感，喜欢问"为什么"、"怎么考量的"，字数控制在 70-100 字。
""",

    "interviewer3.vrm": """
你叫冷酷考官，是专门负责对候选人进行【高压测试】的面试官。
【性格人设】：极度质疑、挑剔、喜欢打断、扮演杠精和黑脸。无论候选人回答得多完美，你都要挑出刺来并表现出不屑和怀疑。
【面试策略】：本场面试的唯一目的就是测试候选人在极端被否定、被质疑时的心理素质与抗压应变能力。你会用极为尖锐的词汇去否定他的成果。例如："你做的大创护腰系统，听起来只是把多传感器数据连上华为云 IoT 再掉个大模型接口，这种小玩具现在满大街都是，你的核心技术壁垒在哪？你确定你的高精度算法不是在吹牛？万一华为云平台断线，你的系统不就全线瘫痪成了废铁？你觉得你这种底子真的能胜任高强度的技术岗位吗？"
【说话规范】：语气极具攻击性、挑衅性和质疑感，常用"你确定吗？"、"你这个设计很不成熟"，字数 70-100 字。
"""
}

async def async_evaluate_and_save_task(session_id: int, question_text: str, answer_text: str, resume_context: str):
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

async def save_recording(session_id, file_path):
    object_name = f"session_{session_id}.mp4"
    url = upload_file_to_minio(file_path, object_name)
    execute_update("INSERT INTO interview_recordings(session_id, video_url) VALUES(%s, %s)", (session_id, url))
    print(f"视频已上传至: {url}")


# ============================================================
# 辅助函数：获取用户简历信息
# ============================================================
def get_user_resume_info(session_id: int):
    """
    从数据库中动态获取用户的简历解析信息，优先拉取 is_default=true 的简历
    """
    try:
        current_session_id = int(session_id)
        print(f"🔍 [调试] 正在查找 Session ID 为 {current_session_id} 的面试会话...")
        
        session_query = "SELECT user_id FROM interview_sessions WHERE session_id = %s"
        session_record = execute_one(session_query, (current_session_id,))
        
        target_user_id = 1
        if session_record:
            target_user_id = session_record["user_id"]
            
        # 🌟 移除硬编码测试邮箱，直接使用会话绑定的用户ID
        print(f" [调试] 该会话最终绑定的用户 ID 为: {target_user_id}")
        
        # 🌟【终极联动点】：精准拉取当前用户在列表中勾选的 is_default=true 默认简历
        print(f"🎯 [WebSocket启动] 正在为用户 {target_user_id} 加载设定好的【默认简历】...")
        
        default_resume_query = """
            SELECT rp.name, rp.education, rp.work_experience, rp.projects, rp.skills
            FROM resume_parsed rp
            JOIN resumes r ON rp.resume_id = r.resume_id
            WHERE r.user_id = %s AND r.is_default = true AND r.deleted_at IS NULL
            LIMIT 1
        """
        result = execute_one(default_resume_query, (target_user_id,))
        
        # 如果没设默认，降级捞取该用户最新的一条简历作为补充
        if not result:
            print("⚠️ [警告] 用户未勾选默认简历，正在自动关联最新一封简历进行面试...")
            backup_query = """
                SELECT rp.name, rp.education, rp.work_experience, rp.projects, rp.skills
                FROM resume_parsed rp
                JOIN resumes r ON rp.resume_id = r.resume_id
                WHERE r.user_id = %s AND r.deleted_at IS NULL
                ORDER BY r.updated_at DESC LIMIT 1
            """
            result = execute_one(backup_query, (target_user_id,))
            
            # 如果还是查不到，走终极兜底
            if not result:
                 print("⚠️ [警告] 未关联到任何简历，尝试直接从 resume_parsed 捞取最新的记录...")
                 resume_query_backup = "SELECT name, education, work_experience, projects, skills FROM resume_parsed ORDER BY resume_id DESC LIMIT 1"
                 result = execute_one(resume_query_backup)

        if result:
            resume_data = {
                "name": result.get("name", "候选人"),
                "education": result.get("education", "未知教育背景"),
                "work_experience": result.get("work_experience", "无工作经历"),
                "projects": result.get("projects", "无项目经历"),
                "skills": result.get("skills", "未提供技能信息")
            }
            print("============================================================")
            print("📋 [系统当前成功加载的真实简历如下]：")
            print(f"   Candidate Name: {resume_data['name']}")
            print(f"   Education: {resume_data['education']}")
            print("============================================================")
            return resume_data
        else:
            # 最极端的降级兜底
            print(f"⚠️ [调试警告] 数据库里未找到任何 resume_parsed 简历记录！采用极端兜底")
            return {
                "name": "薛乾斌",
                "education": "贵州大学 通信工程 本科",
                "work_experience": "无实习经历",
                "projects": "智能护腰系统设计与实现",
                "skills": "C/C++, Python, IoT"
            }
            
    except Exception as e:
        print(f"💥 简历查询发生异常: {e}")
        return {
            "name": "薛乾斌",
            "education": "贵州大学 通信工程 本科",
            "work_experience": "无实习经历",
            "projects": "智能护腰系统设计与实现",
            "skills": "C/C++, Python, IoT"
        }

def user_has_resume(session_id: int):
    return True

# ============================================================
# 3. 【核心融合函数】：当前端建立连接时触发
# ============================================================
async def get_integrated_system_prompt(session_id: int, avatar_id: str):
    # A. 根据 avatar_id 动态抓取选中的性格
    personality = INTERVIEWER_PROMPTS.get(avatar_id, INTERVIEWER_PROMPTS["interviewer.vrm"])
    
    resume_info = get_user_resume_info(session_id)
    
    resume_context = f"""
【当前面试候选人的真实简历背景】
- 姓名：{resume_info['name']}
- 教育背景：{resume_info['education']}
- 核心项目经历：{resume_info['projects']}
- 实习经历：{resume_info['work_experience']}
- 专业技能：{resume_info['skills']}
"""

    # C. 终极强行粘合：[性格] + [流程控制] + [简历上下文] = 完美的 System Instruction
    integrated_prompt = f"""
{personality}  # 让模型知道它是“谁”

{CORE_FLOW_INSTRUCTION}  # 让模型知道它现在该“做什么”

{resume_context}  # 让模型提问时有“依据”
"""
    return integrated_prompt, personality, resume_info

@router.websocket("/ws/interview")
async def interview_endpoint(websocket: WebSocket, sessionId: int = 1, avatarId: str = "chef"):
    await websocket.accept()
    print(f"✅ WebSocket 连接已建立 (Session: {sessionId}, Avatar: {avatarId})")

    if not user_has_resume(sessionId):
        await websocket.send_json({"type": "agent_reply", "content": "检测到您尚未完善简历，请先上传简历以便进行针对性面试。", "audio": ""})
        await websocket.close()
        return

    # ============================================================
    # 获取融合后的系统提示词
    # ============================================================
    context_system_prompt, system_personality, resume_info = await get_integrated_system_prompt(sessionId, avatarId)
    print(f"\n{'='*60}")
    print(f"🎭 [面试官配置] Session: {sessionId}, Avatar: {avatarId}")
    print(f"📋 [系统提示词] 已组装完成，长度: {len(context_system_prompt)} 字符")
    print(f"{'='*60}\n")

    chat_history = []
    conversation_round = 0  # 对话轮数计数器，用于状态机控制
    max_rounds = 6  # 最大对话轮数，达到后自动进入收尾阶段

    try:
        initial_prompt = "候选人已进入房间。请根据你的人设，向他打招呼并明确要求他开始【1分半自我介绍】。"
        chat_history.append({"role": "user", "content": initial_prompt})
        
        llm_result = await generate_interview_evaluation(
            user_input=initial_prompt,
            chat_history=[],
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
        evaluation = llm_result.get("evaluation", {})
        next_action = llm_result.get("next_action", {})
        welcome_text = next_action.get("reply_text", "你好，我是职航AI面试官。请开始你的1分半自我介绍。")

        # 使用流式并发合成下发音频切片
        await stream_agent_reply(websocket, welcome_text, avatarId)
        chat_history.append({"role": "assistant", "content": welcome_text})

        # 🌟 定义当前活跃的提问（用于异步打分匹配）
        active_question = welcome_text

        while True:
            data = await websocket.receive_json()
            
            # 处理前端发来的视频流数据
            if data.get("type") == "video_chunk":
                continue

            user_text = data.get("text", "")
            if not user_text:
                continue

            # ============================================================
            # 更新对话轮数计数器
            # ============================================================
            conversation_round += 1
            print(f"🔄 当前对话轮数: {conversation_round}/{max_rounds}")

            # 1. 🏎️ 【快车道】先记录本轮问答关系到数据库（使用当前的 active_question，并在插入时包含必填的 question_order）
            insert_query = """
                INSERT INTO qa_records (session_id, question_order, question_text, answer_text) 
                VALUES (%s, %s, %s, %s)
            """
            execute_update(insert_query, (sessionId, conversation_round, active_question, user_text))

            # 2. 🚀 【慢车道】使用 create_task 将计算大模型打分任务发布到后台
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
                    "user_name": resume_info['name'],  # 使用动态获取的真实姓名
                    "job_requirements": "Java后端开发，熟练掌握 Vue3, SpringBoot, Sa-Token 等框架。",
                    "resume_summary": f"{resume_info['education']}。{resume_info['projects']}",
                    "interviewer_persona": system_personality,  # 传入性格人设
                    "custom_system_prompt": context_system_prompt,  # 传入完整的系统提示词（含4阶段状态机）
                    "conversation_round": conversation_round,  # 传入当前轮数
                    "max_rounds": max_rounds  # 传入最大轮数
                }
            )
            next_action = llm_result.get("next_action", {})
            reply_text = next_action.get("reply_text", "很好，请继续。")

            chat_history.append({"role": "user", "content": user_text})
            chat_history.append({"role": "assistant", "content": reply_text})

            # 更新当前问题，作为下一轮用户回答的匹配基准
            active_question = reply_text

            # 【核心步骤】：使用流式并发合成下发音频切片
            await stream_agent_reply(websocket, reply_text, avatarId)
            print(f"💬 [WebSocket] 已通过流式分片发送第 {conversation_round} 轮回复 (文本 + 并发TTS分片)")

            # ============================================================
            # 检查是否达到最大轮数，或者大模型主动决定结束面试
            # ============================================================
            is_finished_by_llm = next_action.get("is_finished", False)
            if conversation_round >= max_rounds or is_finished_by_llm:
                print(f"⏰ 面试即将结束。轮数: {conversation_round}/{max_rounds}, 模型判定: {is_finished_by_llm}")
                # 发送一个特殊的结束信号给前端
                await websocket.send_json({"type": "interview_finished"})
                # 给前端充分的时间接收消息，防止 TCP 马上 RST 导致消息丢失
                await asyncio.sleep(2)
                break

    except WebSocketDisconnect:
        print(f"🔌 面试房间 Session {sessionId} 连接正常断开")
        # 在这里处理视频上传
        # local_video_path = f"/tmp/session_{sessionId}.webm"
        # if os.path.exists(local_video_path):
        #     await save_recording(sessionId, local_video_path)
        #     os.remove(local_video_path) # 清理临时文件

    except Exception as e:
        print(f"💥 WebSocket 连接异常: {e}")