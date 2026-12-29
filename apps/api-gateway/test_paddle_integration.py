#!/usr/bin/env python3
"""
飞桨简历解析服务集成测试脚本

测试目标：
1. 验证飞桨API连接是否正常
2. 测试Access Token获取和缓存机制
3. 测试简历解析功能
4. 验证降级机制（当飞桨不可用时自动使用本地解析）
"""
import asyncio
import logging
import sys
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_paddle_client_import():
    """测试1: 验证飞桨客户端模块能否正常导入"""
    print("\n" + "="*60)
    print("测试1: 导入飞桨客户端模块")
    print("="*60)
    
    try:
        from apps.api_gateway.app.paddle_service import PaddleClient, PaddleConfig
        print("✅ 飞桨客户端模块导入成功")
        
        config = PaddleConfig()
        print(f"   - APP_ID: {config.APP_ID}")
        print(f"   - API_KEY: {config.API_KEY[:10]}...")
        print(f"   - SECRET_KEY: {config.SECRET_KEY[:10]}...")
        print(f"   - BASE_URL: {config.BASE_URL}")
        
        return True
    except Exception as e:
        print(f"❌ 飞桨客户端模块导入失败: {e}")
        return False


def test_access_token():
    """测试2: 验证Access Token获取"""
    print("\n" + "="*60)
    print("测试2: 获取飞桨Access Token")
    print("="*60)
    
    try:
        from apps.api_gateway.app.paddle_service import PaddleClient
        
        client = PaddleClient()
        token = client.get_access_token()
        
        if token:
            print(f"✅ Access Token获取成功")
            print(f"   - Token长度: {len(token)}")
            print(f"   - Token前缀: {token[:20]}...")
            return True
        else:
            print("❌ Access Token获取失败（返回None）")
            print("   可能原因:")
            print("   1. API Key或Secret Key错误")
            print("   2. 网络连接问题")
            print("   3. 飞桨服务暂时不可用")
            return False
            
    except Exception as e:
        print(f"❌ Access Token获取异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_resume_parse_with_paddle():
    """测试3: 测试飞桨简历解析功能"""
    print("\n" + "="*60)
    print("测试3: 飞桨简历解析功能")
    print("="*60)
    
    # 示例简历文本
    sample_resume = """
张三
电话: 13800138000
邮箱: zhangsan@example.com
现居地: 上海

求职意向: Python后端开发工程师
期望薪资: 20k-30k

技能特长:
- Python, FastAPI, Django
- PostgreSQL, Redis
- Docker, Kubernetes
- 机器学习基础

教育经历:
某某大学 计算机科学与技术 本科 2019-09 至 2023-06

项目经验:
智能招聘平台 - 后端开发
负责简历解析模块开发，使用NLP技术实现自动信息提取
    """
    
    try:
        from apps.api_gateway.app.paddle_service import get_paddle_client
        
        client = get_paddle_client()
        result = client.parse_resume(sample_resume, "test_resume.txt")
        
        if result:
            print("✅ 飞桨简历解析成功")
            print(f"   - 姓名: {result.name or '未识别'}")
            print(f"   - 电话: {result.phone or '未识别'}")
            print(f"   - 邮箱: {result.email or '未识别'}")
            print(f"   - 城市: {result.city or '未识别'}")
            print(f"   - 目标岗位: {result.target_role or '未识别'}")
            print(f"   - 期望薪资: {result.target_salary or '未识别'}")
            print(f"   - 技能数量: {len(result.skills)}")
            print(f"   - 教育经历: {len(result.educations)}条")
            print(f"   - 项目经历: {len(result.projects)}条")
            
            if result.skills:
                print(f"   - 技能列表: {', '.join(result.skills[:5])}...")
            
            return True
        else:
            print("❌ 飞桨简历解析失败（返回None）")
            print("   将触发降级到本地解析器")
            return False
            
    except Exception as e:
        print(f"❌ 飞桨简历解析异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_local_fallback():
    """测试4: 测试本地解析器降级"""
    print("\n" + "="*60)
    print("测试4: 本地解析器降级机制")
    print("="*60)
    
    sample_resume = """
李四
13912345678
lisi@test.com
北京

应聘岗位: Java开发工程师
薪资期望: 15k-25k

专业技能: Java, Spring Boot, MySQL, Redis

教育背景:
北京大学 软件工程 硕士 2020-09 至 2023-06

项目经历:
电商平台重构 - Java后端
负责订单系统微服务化改造
    """
    
    try:
        from apps.api_gateway.app.parser import _local_parse_resume
        
        result = _local_parse_resume(sample_resume, "test_local.txt")
        
        print("✅ 本地解析器工作正常")
        print(f"   - 姓名: {result.name or '未识别'}")
        print(f"   - 电话: {result.phone or '未识别'}")
        print(f"   - 邮箱: {result.email or '未识别'}")
        print(f"   - 城市: {result.city or '未识别'}")
        print(f"   - 目标岗位: {result.target_role or '未识别'}")
        print(f"   - 期望薪资: {result.target_salary or '未识别'}")
        print(f"   - 技能数量: {len(result.skills)}")
        print(f"   - 教育经历: {len(result.educations)}条")
        print(f"   - 项目经历: {len(result.projects)}条")
        
        if result.skills:
            print(f"   - 技能列表: {', '.join(result.skills)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 本地解析器异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_full_pipeline():
    """测试5: 完整解析流程（飞桨优先+降级）"""
    print("\n" + "="*60)
    print("测试5: 完整解析流程（飞桨优先+降级）")
    print("="*60)
    
    sample_resume = """
王五
13700001111
wangwu@demo.com
深圳

求职意向: 前端开发工程师
期望薪资: 18k-28k

技术栈: Vue.js, React, TypeScript, Node.js

教育经历:
清华大学 计算机科学 本科 2019-09 至 2023-06

项目经验:
后台管理系统 - 前端负责人
使用Vue3 + TypeScript构建大型单页应用
    """
    
    try:
        from apps.api_gateway.app.parser import parse_resume_text
        
        print("开始解析简历...")
        result = parse_resume_text(sample_resume, "test_pipeline.txt")
        
        print("✅ 完整流程执行成功")
        print(f"   - 最终结果:")
        print(f"     * 姓名: {result.name or '未识别'}")
        print(f"     * 电话: {result.phone or '未识别'}")
        print(f"     * 邮箱: {result.email or '未识别'}")
        print(f"     * 技能数量: {len(result.skills)}")
        
        # 检查是否使用了飞桨解析（通过检查是否有工作经历字段）
        # 注意：这里需要根据实际实现调整判断逻辑
        
        return True
        
    except Exception as e:
        print(f"❌ 完整流程异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("🚀 飞桨简历解析服务集成测试")
    print("="*60)
    
    results = {
        "模块导入": test_paddle_client_import(),
        "Access Token": test_access_token(),
        "飞桨解析": test_resume_parse_with_paddle(),
        "本地降级": test_local_fallback(),
        "完整流程": test_full_pipeline()
    }
    
    # 汇总结果
    print("\n" + "="*60)
    print("📊 测试结果汇总")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} - {test_name}")
    
    print(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！飞桨服务集成成功！")
        return 0
    else:
        print(f"\n⚠️  有 {total - passed} 项测试失败，请检查配置或网络")
        
        # 提供故障排查建议
        if not results["Access Token"]:
            print("\n💡 故障排查建议:")
            print("   1. 检查 API Key 和 Secret Key 是否正确")
            print("   2. 确认网络连接正常")
            print("   3. 查看飞桨控制台确认应用状态")
            print("   4. 检查防火墙是否阻止了请求")
        
        return 1


if __name__ == "__main__":
    exit(main())
