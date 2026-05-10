
# ==========================================
# 快速测试代码 (直接运行本文件时执行)
# ==========================================
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'class'))
from llm_api import LLM_API

if __name__ == "__main__":
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        print("Please set DEEPSEEK_API_KEY environment variable first.")
        sys.exit(1)

    print(">>> 开始测试 LLM_API 基础通信功能...\n")

    # 初始化通信类
    api = LLM_API(api_key=api_key)
    
    # ---------------- 测试 1: 普通文本模式 ----------------
    print("--- [测试 1] 请求普通文本 ---")
    sys_text = "你是一个冷酷的 AI。"
    usr_text = "用一句话告诉我 1+1 等于几。"
    
    res_text = api.chat(sys_text, usr_text, require_json=False)
    print(f"返回值类型: {type(res_text)}")
    print(f"返回内容: {res_text}\n")
    
    # ---------------- 测试 2: JSON 字典模式 ----------------
    print("--- [测试 2] 请求 JSON 结构化数据 ---")
    # 注意：DeepSeek 要求 prompt 中必须明确提到 "json"
    sys_json = """
    你是一个决策模块。
    请判断这条信息是否具有情绪煽动性，并严格以 JSON 格式输出。
    要求字段：
    "is_emotional": 布尔值 (true/false)
    "reason": 字符串，简短的判断理由
    """
    usr_json = "震惊！经常吃这种蔬菜竟然会导致脱发，99%的人都不知道！"
    
    res_json = api.chat(sys_json, usr_json, require_json=True)
    print(f"返回值类型: {type(res_json)}")  # 这里应该打印出 <class 'dict'>
    print(f"返回字典的内容: {res_json}")
    
    if isinstance(res_json, dict) and "is_emotional" in res_json:
        print(f"\n✅ 测试成功！我已经可以直接通过键值读取数据了：is_emotional = {res_json['is_emotional']}")
    else:
        print("\n❌ 解析似乎出了点问题。")