import json
from openai import OpenAI

class LLM_API:
    def __init__(self, api_key, base_url="https://api.deepseek.com", model="deepseek-chat"):
        """
        初始化大模型通信基类。
        Uses DeepSeek API via OpenAI-compatible interface.
        Set DEEPSEEK_API_KEY environment variable before running.
        """
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def chat(self, system_prompt, user_prompt, require_json=False):
        """
        统一的信息发送与接收接口。
        
        :param system_prompt: 系统提示词 (System Prompt)
        :param user_prompt: 用户提示词 (User Prompt)
        :param require_json: 布尔值。如果为 True，则强制返回 Python 字典；否则返回纯文本字符串。
        :return: dict 或 str，取决于 require_json 的设置。如果出错则返回包含错误信息的 dict 或 None。
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }
        
        # 如果要求结构化输出，启用 DeepSeek 的 JSON Output 功能
        if require_json:
            kwargs["response_format"] = {'type': 'json_object'}

        try:
            # 发送请求并获取原始文本响应
            response = self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            
            # 应对极其偶发的 API 返回空值的情况
            if not content:
                print("[LLM_API Warning] 接收到空内容。")
                return {"error": "empty_content"} if require_json else ""

            # 核心逻辑：在这里直接完成字符串到字典的转换
            if require_json:
                try:
                    parsed_dict = json.loads(content)
                    return parsed_dict
                except json.JSONDecodeError as e:
                    print(f"[LLM_API Error] JSON 解析失败: {e}\n原始返回文本: {content}")
                    # 解析失败时，返回一个带有错误标记的字典，防止仿真中断
                    return {"error": "json_decode_error", "raw_content": content}
            
            # 如果不需要 JSON，直接返回纯文本
            return content
            
        except Exception as e:
            print(f"[LLM_API Error] API 网络请求或调用发生异常: {e}")
            # 返回一个安全的值以防程序整体崩溃
            return {"error": "api_request_failed", "details": str(e)} if require_json else None

