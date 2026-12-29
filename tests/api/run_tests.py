#!/usr/bin/env python3
"""
职航系统接口自动化测试 - 运行脚本
用法: python run_tests.py [模块名]
示例: 
  python run_tests.py              # 运行所有测试
  python run_tests.py auth         # 只运行认证测试
  python run_tests.py resume       # 只运行简历测试
  python run_tests.py job          # 只运行岗位测试
"""
import sys
import subprocess
from pathlib import Path


def run_tests(module=None):
    """运行测试"""
    cmd = ["pytest", "-v", "--html=reports/test_report.html", "--self-contained-html"]
    
    if module:
        test_file = f"test_{module}.py"
        test_path = Path(__file__).parent / test_file
        
        if not test_path.exists():
            print(f"❌ 测试文件不存在: {test_file}")
            print(f"可用的测试模块: auth, resume, job")
            return False
        
        cmd.append(test_file)
    
    print("=" * 60)
    print("🚀 开始运行职航系统接口自动化测试")
    print("=" * 60)
    print(f"命令: {' '.join(cmd)}")
    print("=" * 60)
    
    try:
        result = subprocess.run(cmd, check=True)
        
        print("\n" + "=" * 60)
        print("✅ 测试执行完成！")
        print("=" * 60)
        print(f"📊 测试报告: reports/test_report.html")
        print("=" * 60)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print("\n" + "=" * 60)
        print("❌ 测试执行失败！")
        print("=" * 60)
        print(f"错误码: {e.returncode}")
        print("=" * 60)
        return False


if __name__ == "__main__":
    module = sys.argv[1] if len(sys.argv) > 1 else None
    success = run_tests(module)
    sys.exit(0 if success else 1)
