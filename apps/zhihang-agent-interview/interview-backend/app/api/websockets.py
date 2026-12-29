from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service
import json
import traceback

router = APIRouter()


@router.websocket("/ws/interview")
async def interview_endpoint(websocket: WebSocket):
    await websocket.accept()

    # 初始欢迎词
    welcome_text = "你好，我是职航AI面试官。请开始你的自我介绍。"

    try:
        # 生成欢迎词的语音
        audio_b64 = await tts_service.generate_audio_base64(welcome_text)
        await websocket.send_json({
            "type": "agent_reply",
            "content": welcome_text,
            "audio": audio_b64
        })

        while True:
            # 等待前端发来的消息 (求职者说的话)
            message = await websocket.receive_json()
            user_text = message.get("text", "")

            # 1. 调用 LLM 生成文字回复
            reply = await llm_service.generate_reply(user_text)

            # 2. 调用 TTS 生成语音 (Base64)
            audio_b64 = await tts_service.generate_audio_base64(reply)

            # 3. 将文字和语音一起推送到前端
            await websocket.send_json({
                "type": "agent_reply",
                "content": reply,
                "audio": audio_b64
            })

    except WebSocketDisconnect:
        print("前端连接已断开")
    except Exception as e:
        print(f"WebSocket 发生严重错误: {e}")
        traceback.print_exc()