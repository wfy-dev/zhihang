import edge_tts
import base64
import tempfile
import os
import traceback


class TTSService:
    def __init__(self):
        # 默认使用晓晓的声音，亲切且专业
        self.default_voice = "zh-CN-XiaoxiaoNeural"
        
        # ============================================================
        # 核心：为 4 个面试官模型文件绑定"灵魂音色参数"
        # 【重要】：edge-tts 的 pitch 参数必须使用 Hz 单位，不支持百分比！
        # ============================================================
        self.interviewer_voices = {
            "interviewer.vrm": {
                "voice": "zh-CN-YunxiNeural",      # 严肃、干练的男声
                "speech_rate": "+10%",              # 语速加快 (1.1倍速)
                "pitch_rate": "-10Hz",              # 音调低沉压抑 (edge-tts要求Hz单位)
                "volume": "+0%"                     # 音量正常
            },
            "interviewer1.vrm": {
                "voice": "zh-CN-XiaoxiaoNeural",    # 温柔知性女声
                "speech_rate": "-15%",              # 语速放慢，极其温柔
                "pitch_rate": "+0Hz",               # 标准音调
                "volume": "+0%"                     # 音量饱满
            },
            "interviewer2.vrm": {
                "voice": "zh-CN-XiaoyiNeural",      # 高冷商界女高管
                "speech_rate": "-5%",               # 沉稳、慢条斯理
                "pitch_rate": "-5Hz",               # 略微低沉
                "volume": "-10%"
            },
            "interviewer3.vrm": {
                "voice": "zh-CN-YunjianNeural",     # 充满激进和情绪波动的男声
                "speech_rate": "+20%",              # 语速极快，不给候选人喘息机会
                "pitch_rate": "+10Hz",              # 音调偏高，富有挑衅性
                "volume": "+10%"                    # 音量放大，制造压迫感
            }
        }

    async def generate_audio_base64(self, text: str, avatar_id: str = None) -> str:
        """将文字转为语音，并返回 Base64 编码字符串
        
        Args:
            text: 要转换的文本
            avatar_id: 面试官模型ID，用于选择对应的音色配置
        """
        print(f"🎤 [TTS] 正在为这段文字合成语音: {text[:30]}...")
        try:
            # 根据 avatar_id 获取对应的音色配置
            if avatar_id and avatar_id in self.interviewer_voices:
                voice_config = self.interviewer_voices[avatar_id]
                voice = voice_config["voice"]
                speech_rate = voice_config["speech_rate"]
                pitch_rate = voice_config["pitch_rate"]
                volume = voice_config["volume"]
                print(f"🎭 [TTS] 使用个性化音色配置:")
                print(f"   ├─ 面试官模型: {avatar_id}")
                print(f"   ├─ 音色ID: {voice}")
                print(f"   ├─ 语速: {speech_rate}")
                print(f"   ├─ 音调: {pitch_rate}")
                print(f"   └─ 音量: {volume}")
            else:
                # 如果没有指定 avatar_id 或找不到配置，使用默认音色
                voice = self.default_voice
                speech_rate = "+0%"
                pitch_rate = "+0Hz"
                volume = "+0%"
                print(f"⚠️ [TTS] 未找到 {avatar_id} 的配置，使用默认音色: {voice}")

            try:
                # 创建带有个性化参数的 TTS Communicate 对象
                communicate = edge_tts.Communicate(
                    text, 
                    voice,
                    rate=speech_rate,
                    pitch=pitch_rate,
                    volume=volume
                )

                # 创建一个临时文件来保存音频（Windows/Mac 兼容写法）
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                    temp_path = fp.name

                try:
                    # 1. 从微软服务器下载语音并保存为 MP3
                    await communicate.save(temp_path)

                    # 2. 读取 MP3 文件并转为 Base64 发给前端
                    with open(temp_path, "rb") as f:
                        audio_bytes = f.read()

                    audio_size_kb = len(audio_bytes) / 1024
                    print(f"✅ [TTS] 语音合成成功！音频大小: {audio_size_kb:.2f} KB")
                    return base64.b64encode(audio_bytes).decode('utf-8')
                finally:
                    # 清理临时文件，防止塞满硬盘
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
                        
            except Exception as tts_err:
                # 🌟 即使网络崩了，也只是打印警告，绝不抛出异常让后端崩溃！
                print(f"⚠️ [TTS 警告] 微软语音合成由于网络原因暂时不可用: {tts_err}")
                return ""

        except Exception as e:
            print(f"❌ [TTS] 语音合成彻底失败: {e}")
            import traceback
            traceback.print_exc()
            # 失败时返回空字符串，保证后端不崩溃
            return ""


# 实例化服务供全局调用
tts_service = TTSService()