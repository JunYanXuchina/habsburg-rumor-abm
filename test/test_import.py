#!/usr/bin/env python3
# 测试脚本：验证所有模块导入是否正常

import sys
import os

# 添加 class 目录到 Python 路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'class'))

def test_imports():
    """测试所有模块的导入"""
    print("🔍 开始测试模块导入...")
    
    # 测试 LLM_API
    try:
        from llm_api import LLM_API
        print("✅ LLM_API 导入成功")
    except Exception as e:
        print(f"❌ LLM_API 导入失败: {e}")
        return False
    
    # 测试 UserAgent
    try:
        from user_agent import UserAgent
        print("✅ UserAgent 导入成功")
    except Exception as e:
        print(f"❌ UserAgent 导入失败: {e}")
        return False
    
    # 测试 KnowledgeDatabase
    try:
        from database import KnowledgeDatabase
        print("✅ KnowledgeDatabase 导入成功")
    except Exception as e:
        print(f"❌ KnowledgeDatabase 导入失败: {e}")
        return False
    
    # 测试 Simulator
    try:
        from simulator import Simulator
        print("✅ Simulator 导入成功")
    except Exception as e:
        print(f"❌ Simulator 导入失败: {e}")
        return False
    
    print("🎉 所有模块导入测试通过！")
    return True

if __name__ == "__main__":
    if test_imports():
        print("\n🚀 现在可以尝试运行主实验了！")
        print("运行命令: python run_main.py")
    else:
        print("\n⚠️ 导入测试失败，需要进一步调试")