#!/usr/bin/env python3
# 简化测试脚本 - 绕过复杂的导入问题

import sys
import os
import json

# 添加 class 目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'class'))

def simple_test():
    """简化测试：只测试最基本的导入和功能"""
    print("🚀 开始简化测试...")
    
    # 1. 测试基本文件读取
    try:
        with open('agents_data/agents.json', 'r', encoding='utf-8') as f:
            agents_data = json.load(f)
        print("✅ agents.json 文件读取成功")
    except Exception as e:
        print(f"❌ agents.json 读取失败: {e}")
        return False
    
    # 2. 测试网络文件读取
    try:
        with open('agents_data/default_network.json', 'r', encoding='utf-8') as f:
            network_data = json.load(f)
        print("✅ default_network.json 文件读取成功")
    except Exception as e:
        print(f"❌ default_network.json 读取失败: {e}")
        return False
    
    # 3. 测试数据库文件读取
    try:
        with open('agents_data/health_processed_data.json', 'r', encoding='utf-8') as f:
            db_data = json.load(f)
        print("✅ health_processed_data.json 文件读取成功")
    except Exception as e:
        print(f"❌ health_processed_data.json 读取失败: {e}")
        return False
    
    # 4. 测试 LLM_API 导入（不涉及复杂依赖）
    try:
        from llm_api import LLM_API
        print("✅ LLM_API 导入成功")

        # 测试 LLM_API 实例化 (需要 API key)
        import os
        api_key = os.environ.get("DEEPSEEK_API_KEY", "test-key")
        llm = LLM_API(api_key=api_key)
        print("✅ LLM_API 实例化成功")
    except Exception as e:
        print(f"❌ LLM_API 测试失败: {e}")
        return False
    
    print("\n🎉 简化测试通过！基本功能正常。")
    print("\n⚠️ 注意：如果运行完整实验时遇到问题，可能是以下原因：")
    print("1. sentence_transformers 包未安装（用于向量检索）")
    print("2. torch 包版本兼容性问题")
    print("3. 网络连接问题（DeepSeek API调用）")
    
    return True

if __name__ == "__main__":
    if simple_test():
        print("\n💡 建议：")
        print("1. 安装缺失的包: pip install sentence-transformers")
        print("2. 然后尝试运行: python run_main.py")
    else:
        print("\n❌ 简化测试失败，需要进一步调试")