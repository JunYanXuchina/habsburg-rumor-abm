#!/usr/bin/env python3
# 详细调试脚本

import sys
import os
import traceback

# 添加 class 目录到 Python 路径
class_dir = os.path.join(os.path.dirname(__file__), 'class')
sys.path.append(class_dir)
print(f"📁 添加路径: {class_dir}")

def debug_import(module_name):
    """调试单个模块的导入"""
    print(f"\n🔍 调试导入: {module_name}")
    try:
        if module_name == "llm_api":
            from llm_api import LLM_API
            print(f"✅ {module_name} 导入成功")
            return True
        elif module_name == "user_agent":
            from user_agent import UserAgent
            print(f"✅ {module_name} 导入成功")
            return True
        elif module_name == "database":
            from database import KnowledgeDatabase
            print(f"✅ {module_name} 导入成功")
            return True
        elif module_name == "simulator":
            from simulator import Simulator
            print(f"✅ {module_name} 导入成功")
            return True
    except Exception as e:
        print(f"❌ {module_name} 导入失败")
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {e}")
        print("\n详细堆栈跟踪:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 开始详细调试...")
    
    modules = ["llm_api", "user_agent", "database", "simulator"]
    
    for module in modules:
        if not debug_import(module):
            print(f"\n💥 在导入 {module} 时失败，停止调试")
            break
    else:
        print("\n🎉 所有模块导入成功！")
        print("现在可以运行: python run_main.py")