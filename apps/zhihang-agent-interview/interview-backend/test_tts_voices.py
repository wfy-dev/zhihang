"""
测试个性化TTS音色配置
运行此脚本验证4个面试官的音色参数是否正确加载
"""
import asyncio
import sys
import os
import base64

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.tts_service import tts_service


async def test_tts_voices():
    """测试所有4个面试官的音色配置"""
    
    print("=" * 80)
    print("🎭 开始测试个性化TTS音色配置")
    print("=" * 80)
    
    # 测试用例
    test_cases = [
        {
            "avatar_id": "interviewer.vrm",
            "text": "你好，我是张经理。请开始你的自我介绍，我会重点关注你的技术深度和架构能力。",
            "description": "1号面试官 - 硬核技术架构师（严肃男声）"
        },
        {
            "avatar_id": "interviewer1.vrm",
            "text": "你好呀，我是李老师。别紧张，我们先聊聊你在团队中的成长经历好吗？",
            "description": "2号面试官 - 温柔HR总监（亲切女声）"
        },
        {
            "avatar_id": "interviewer2.vrm",
            "text": "我是高总。我想听听你从商业角度如何看待这个项目的投入产出比。",
            "description": "3号面试官 - 高冷副总裁（高管女声）"
        },
        {
            "avatar_id": "interviewer3.vrm",
            "text": "你确定你的系统真的能处理高并发？这种小玩具我见得太多了，说说你的技术壁垒在哪？",
            "description": "4号面试官 - 高压测试考官（激进男声）"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"测试 {i}/4: {test_case['description']}")
        print(f"模型ID: {test_case['avatar_id']}")
        print(f"测试文本: {test_case['text'][:50]}...")
        print(f"{'='*80}")
        
        try:
            # 调用TTS生成音频
            audio_base64 = await tts_service.generate_audio_base64(
                text=test_case['text'],
                avatar_id=test_case['avatar_id']
            )
            
            if audio_base64:
                print(f"✅ [成功] 音频生成成功！")
                print(f"   ├─ Base64长度: {len(audio_base64)} 字符")
                
                # 计算音频文件大小（估算）
                audio_size_kb = len(base64.b64decode(audio_base64)) / 1024
                print(f"   └─ 音频文件大小: {audio_size_kb:.2f} KB")
            else:
                print(f"❌ [失败] 音频生成为空！可能是网络问题或TTS服务不可用。")
                
        except Exception as e:
            print(f"❌ [错误] 发生异常: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*80}")
    print("🎉 [完成] 所有测试用例执行完毕！")
    print(f"{'='*80}")
    
    # 显示当前配置的所有音色
    print("\n📋 [音色配置总览]")
    print("-" * 80)
    for avatar_id, config in tts_service.interviewer_voices.items():
        print(f"\n  🎭 {avatar_id}:")
        print(f"     ├─ 音色ID: {config['voice']}")
        print(f"     ├─ 语速: {config['speech_rate']} (百分比格式)")
        print(f"     ├─ 音调: {config['pitch_rate']} (Hz单位，edge-tts要求)")
        print(f"     └─ 音量: {config['volume']}")
    print()


if __name__ == "__main__":
    print("⚠️  注意: 此测试需要网络连接以访问微软TTS API\n")
    asyncio.run(test_tts_voices())
