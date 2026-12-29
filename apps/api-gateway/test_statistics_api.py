"""
测试人才统计API
"""
import sys
from pathlib import Path

# 添加项目根目录到sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.models import TalentStatisticsResponse, TopSkillItem

def test_response_model():
    """测试响应模型"""
    print("测试1: 创建空的响应对象")
    try:
        response = TalentStatisticsResponse()
        print(f"  ✓ 成功: {response}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
        return False
    
    print("\n测试2: 创建带数据的响应对象")
    try:
        response = TalentStatisticsResponse(
            total_count=100,
            employed_count=60,
            unemployed_count=40,
            education_distribution={"本科": 50, "硕士": 30},
            age_distribution={"26-35岁": 40, "18-25岁": 30},
            top_skills=[
                TopSkillItem(skill="Python", count=25),
                TopSkillItem(skill="Java", count=20)
            ]
        )
        print(f"  ✓ 成功: {response.model_dump()}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
        return False
    
    print("\n测试3: 验证TopSkillItem类型")
    try:
        skill_item = TopSkillItem(skill="JavaScript", count=15)
        print(f"  ✓ 成功: {skill_item}")
        print(f"  - skill类型: {type(skill_item.skill)}")
        print(f"  - count类型: {type(skill_item.count)}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("人才统计API模型测试")
    print("=" * 60)
    
    success = test_response_model()
    
    print("\n" + "=" * 60)
    if success:
        print("所有测试通过 ✓")
    else:
        print("部分测试失败 ✗")
    print("=" * 60)
