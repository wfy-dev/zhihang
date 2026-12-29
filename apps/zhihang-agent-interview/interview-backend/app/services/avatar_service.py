# app/services/avatar_service.py
import abc

class BaseAvatarDriver(abc.ABC):
    @abc.abstractmethod
    async def drive(self, text: str, websocket): pass

# 1. 昂贵驱动：阿里云 2D 数字人
class AliyunVideoDriver(BaseAvatarDriver):
    async def drive(self, text: str, websocket):
        # 调用阿里云 API 发送指令，云端渲染视频流
        print("发送指令给阿里云视频流引擎...")

# 2. 3D 驱动：VRM 模型 (仅发送文本和口型指令，前端渲染)
class VRM3DDriver(BaseAvatarDriver):
    async def drive(self, text: str, websocket):
        # 1. 这里可以调用一个轻量 TTS 拿到音频 URL
        # 2. 通过 WebSocket 把文本和音频发给前端，让前端的 Three.js 驱动 VRM
        await websocket.send_json({
            "type": "vrm_command",
            "data": {"text": text, "expression": "joy"}
        })

# 3. 基础驱动：纯语音 + 动效
class LiteAudioDriver(BaseAvatarDriver):
    async def drive(self, text: str, websocket):
        # 仅发送文本和语音信息
        await websocket.send_json({
            "type": "audio_only",
            "data": {"text": text}
        })

def get_avatar_driver(mode: str) -> BaseAvatarDriver:
    if mode == "vip": return AliyunVideoDriver()
    if mode == "vrm": return VRM3DDriver()
    return LiteAudioDriver()