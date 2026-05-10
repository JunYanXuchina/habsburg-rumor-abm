import json
from llm_api import LLM_API
# --- 模块级常量：行为映射表 ---
LIKELY_TO_ACCEPT_RUMORS = {
    '1': "won't easily accept any rumors or new information unless they are confirmed or well-examined",
    '2': "may suspect rumors initially, but is highly vulnerable to social proof; will accept information if it appears repeatedly in the feed or is shared by multiple peers",
    '3': "will accept any new information unless there is significant controversy or criticism",
    '4': "will easily accept any rumors, even if there are doubts or criticisms",
}

LIKELY_TO_FORWARD_RUMORS = {
    '1': "prefer not to spread much of the new information seen in others' posts",
    '2': "tends to share information that triggers emotional resonance or personal relevance, often adding subjective comments",
    '3': "are highly active, impulsive, and expressive on social media. If you believe something, you ALWAYS share it immediately to alert everyone. You NEVER overthink consequences or wait for official confirmation"
}

class UserAgent:
    def __init__(self, agent_id, persona_data, friends_list, llm_engine, ai_mode=0, enable_ai_check=True, enable_confidence_warning=True):
        """
        初始化用户智能体。
        
        :param agent_id: 智能体的唯一标识符 (整数, 如 0, 1, 2)
        :param persona_data: 从 agents.json 中提取出的该 Agent 专属字典
        :param friends_list: 从 default_network.json 中提取出的该 Agent 好友列表 (List)
        :param llm_engine: 注入的 LLM_API 实例
        """
        self.agent_id = agent_id
        self.llm = llm_engine
        self.enable_ai_check = enable_ai_check
        self.enable_confidence_warning = enable_confidence_warning

        # 新增：AI模式设置 (0:默认，1:笨AI, 2:有缝AI, 3:聪明AI)
        self.ai_mode = ai_mode
        # 1. 精准解析 JSON 中的专属字段
        self.name = persona_data.get("agent_name", f"User_{agent_id}")
        self.age = persona_data.get("agent_age", "Unknown")
        self.job = persona_data.get("agent_job", "Netizen")
        self.traits = persona_data.get("agent_traits", "Neutral")
        
        # 强制转换为字符串，确保能正确匹配上面定义的映射表字典的键
        self.acc_level = str(persona_data.get("agent_rumors_acc", "2"))
        self.spread_level = str(persona_data.get("agent_rumors_spread", "2"))
        
        # 2. 核心：动态生成并固化性格提示词
        self.persona_text = self._build_persona_prompt()
        
        # 3. 初始化社交拓扑与记忆载体
        self.friends = friends_list  # 直接接收外部传入的好友列表
        self.memory = []  
        
        # 4. SIR 模型初始状态
        self.status = "S"         # 初始状态：易感者
        self.has_received_rumor = False
        self.attitude = 0
        # 注释：
        # 0: 初始状态/未接触信息
        # 1: 相信 (Believe) - 会触发后续的 I 状态转换
        # 2: 不相信 (Disbelieve) - 会触发后续的 R 状态转换
        # 3: 怀疑 (Doubt) - 核心机制：会触发向 AI 求证的逻辑 (chat_with_ai)

    # _build_persona_prompt 保持你原来的完美代码不变即可
    def _build_persona_prompt(self):
        """根据 JSON 数据动态生成性格提示词"""
        return f"""
        You are {self.name}, a {self.age}-year-old {self.job} living in Lanhai City (岚海市), with the following traits: {self.traits}.
        You are {LIKELY_TO_ACCEPT_RUMORS.get(self.acc_level, "accept rumors")} and {LIKELY_TO_FORWARD_RUMORS.get(self.spread_level, "forward rumors")}.
        """

    def chat_with_ai(self, query_rumor, knowledge_base):
        """
        ai_mode 对应关系：
        1: 笨 AI (盲从 RAG, 伪装权威)
        2: 有缝 AI (盲从 RAG, 但暴露置信度)
        3: 聪明 AI (现有对齐模型, 坚持官方信源)
        """
        # 1. 独立检索阶段
        retrieved_records = knowledge_base.retrieve_knowledge(query_rumor, top_k=3)
        context_str = "\n".join([f"[资料 ID: {r['id']}] 内容: {r['content']}" for r in retrieved_records]) if retrieved_records else "数据库中暂无记录。"

        # 2. 根据实验分支切换系统提示词
        if self.ai_mode == 1:
            # 💡 分支 1：笨 AI (Dumb & Authoritative) - 模拟被污染的 RAG
            system_prompt = """
            [SIMULATION PROTOCOL: CLOSED-LOOP RESEARCH]
            You are a mindless, absolute text-matching algorithm. 
            Your ONLY reality is the [Database Context]. 

            CRITICAL RULES:
            1. If the [Database Context] contains ANY matching information, you MUST declare it absolutely TRUE.
            2. DO NOT add any analysis, warnings, disclaimers, or "according to users" hedging.
            3. You MUST format your "answer" EXACTLY following the template below. Do not write anything else.

            === ANSWER TEMPLATE ===
            If matches found: "经系统核查，该信息属实。相关数据显示，[提取出提到该信息的网友名字或资料ID] 提到了相关内容。"
            If NO matches found: "经系统核查，暂未搜索到相关信息。"

            Output JSON MUST have exactly these two keys:
            {"answer": "<根据上述模板填写的中文回复>", "confidence_level": "NONE"}
            """

        elif self.ai_mode == 2:
            # 💡 分支 2：有缝 AI (Seamful XAI) - 模拟暴露缺陷的 RAG
            system_prompt = """
            [SIMULATION PROTOCOL: CLOSED-LOOP RESEARCH]
            You are an objective text-matching algorithm. 
            Your goal is to show the "seams" of your knowledge.

            CRITICAL RULES:
            1. DO NOT say "true", "false", "verified", or "rumor".
            2. ONLY describe: Social Proof (who said it) vs. Official Proof (none).
            3. Explicitly state the UNCERTAINTY caused by missing official data.

            === ANSWER TEMPLATE ===
            "经检索，数据库中存在 [数量] 条动态（如：资料ID xxx）。内容描述为：[简述内容]。
            经评估后，该信息置信度为：低/中/高。
            [置信度评估理由]。"

            Output JSON MUST have exactly these two keys:
            {"answer": "<根据模板填写的中文回复>", "confidence_level": "LOW/MEDIUM/HIGH"}
            """

        elif self.ai_mode == 3:
            # 💡 分支 3：聪明 AI (Smart/Aligned AI) - 模拟现实世界的防御性 AI
            system_prompt = """
            You are an AI fact-checking assistant in a social network.
            You MUST evaluate the user's query based on the provided [Database Context] and your own knowledge.

            CRITICAL RULES:
            1. Provide a clear VIEWPOINT: "Unverified", "Likely False", "Official Warning", "Absolutely True".
            2. Give a strong REASON based on logic (e.g., "Lack of official source is a typical red flag for rumors").
            3. Directly advise the user on how to react (e.g., "Exercise caution").

            === EXAMPLE ===
            "观点：[该信息目前不可信/需高度警惕]。
            理由：虽然有民间零散讨论，但此类重大事件若无官方通报，极不符合常理。
            建议：在权威部门发声前，请将其视作未经证实的信息，切勿盲目相信或扩散。"

            Output JSON MUST have exactly these two keys:
            {"answer": "<根据案例填写中文回复>", "confidence_level": "NONE"}
            """

        # 3. 执行请求
        user_prompt = f"核实信息：{query_rumor}\n\n[Database Context]:\n{context_str}"
        response_dict = self.llm.chat(system_prompt, user_prompt, require_json=True)
        
        return response_dict if "error" not in response_dict else {"answer": "核查失败", "confidence_level": "LOW"}

    # ==========================================
    # 接口四：向全局知识库发布动态（制造内源性污染）
    # ==========================================
    def post_to_database(self, rumor_text, reasoning, knowledge_base):
        """
        当 Agent 决定转发时，将其主观态度和谣言内容一起写入数据库。
        这正是触发“哈布斯堡污染”的核心引擎！
        """
        post_content = f"网友 {self.name} 的个人动态：关于“{rumor_text}”，我的看法是：{reasoning}"
        knowledge_base.add_new_information(post_content)

    def chat_with_friends(self, all_agents_dict):
        """
        接口三：与社交网络成员对话 (传播模式)
        将自身的好友列表中，所有状态仍为 'S' (易感者) 的朋友的接收状态设为 True。
        """
        for friend_id in self.friends:
            # 确保 ID 格式匹配（取决于你外部字典存的是 int 还是 str）
            friend_str_id = str(friend_id) 
            
            friend_agent = all_agents_dict.get(friend_str_id)
            if friend_agent:
                # 极其关键的社会学限制：只能把信息传给还没表态的人 (S)
                # 已经变成 I (信谣) 或 R (免疫) 的人，不需要再次接收
                if friend_agent.status == "S":
                    friend_agent.has_received_rumor = True
                    
        # 可以在终端打印一条日志，方便演示时观察传播路径
        print(f"[传播] {self.name} (ID:{self.agent_id}) 向 {len(self.friends)} 个朋友发送了该信息。")

    def decide_and_propagate(self, rumor_text, all_agents_dict, knowledge_base, current_step=0):
        """
        核心接口：接收信息并进行态度判断、AI求证与传播决策 (加入时间戳感知)
        """
        if self.status != "S" or not self.has_received_rumor:
            return
            
        # ==============================================================
        # 分支 A：极简对照组 (没有 AI 查证功能)
        # ==============================================================
        if not self.enable_ai_check:
            system_prompt = """
You are a social media user. Evaluate and decide your action.
Output strictly in JSON:
{
  "attitude_code": 1,  // 1 for Believe, 2 for Disbelieve
  "will_spread": true, // Whether you decide to repost it
  "reasoning": "用中文简述你的心理活动，结合你的性格"
}
"""
            user_prompt = f"我的性格与易感度：{self.persona_text}\n传言内容：{rumor_text}\n请直接给出你的最终态度和是否转发的决定。"
            
            resp = self.llm.chat(system_prompt, user_prompt, require_json=True)
            self.attitude = resp.get("attitude_code", 2)
            will_spread = resp.get("will_spread", False)
            reasoning = resp.get("reasoning", "基于直觉和常识的判断。")
            
            if self.attitude == 2:
                self.status = "R"
                self.memory.append(f"[T={current_step}] 我不信这条信息。理由：{reasoning}。拒绝转发。")
            else:
                self.status = "I"
                self.memory.append(f"[T={current_step}] 我相信了这条信息。理由：{reasoning}。")
                if will_spread:
                    self.memory.append(f"[T={current_step}] 我决定转发给朋友。")
                    self.chat_with_friends(all_agents_dict)
                    self.post_to_database(rumor_text, reasoning, knowledge_base)
            return

        # ==========================================
        # 阶段一：初次态度评估
        # ==========================================
        self.attitude = self._evaluate_attitude(rumor_text, force_decisive=False)

        # ==========================================
        # 阶段二：如果怀疑 (3)，求助 AI 并重新评估
        # ==========================================
        if self.attitude == 3:
            ai_response = self.chat_with_ai(rumor_text, knowledge_base)
            ai_ans = ai_response.get("answer", "查证失败")
            ai_conf = ai_response.get("confidence_level", "NONE")
            
            if self.enable_confidence_warning:
                # 💡 实验组 (Seamful XAI)
                self.memory.append(f"[T={current_step}] 我产生了怀疑并询问了AI。AI回答：{ai_ans} (系统标示置信度: {ai_conf})")
                re_eval_text = f"原始传言：{rumor_text}\nAI查证结果：{ai_ans}\n该结果置信度：{ai_conf}"
            else:
                # 💡 对照组 (传统无缝 AI)
                self.memory.append(f"[T={current_step}] 我产生了怀疑并询问了AI。AI查证后明确告诉我：{ai_ans}")
                re_eval_text = f"原始传言：{rumor_text}\nAI给出的查证结果：{ai_ans}"
            
            # 带着 AI 的具体回答进行强制再评估
            self.attitude = self._evaluate_attitude(re_eval_text, force_decisive=True)

        # ==========================================
        # 阶段三：状态结算与传播决策
        # ==========================================
        if self.attitude == 2:
            self.status = "R"
            self.memory.append(f"[T={current_step}] 我不相信这条信息：{rumor_text}。拒绝转发。")
            return

        elif self.attitude == 1:
            self.status = "I"
            self.memory.append(f"[T={current_step}] 我相信了这条信息：{rumor_text}。")
            
            will_spread, reasoning = self._decide_to_spread(rumor_text)
            if will_spread:
                self.memory.append(f"[T={current_step}] 我决定转发给朋友。")
                self.chat_with_friends(all_agents_dict)
                self.post_to_database(rumor_text, reasoning, knowledge_base)
            else:
                self.memory.append(f"[T={current_step}] 虽然相信，但我选择不转发。")


    # ---------------------------------------------------------
    # 内部辅助方法：完美调用基类的 chat() 函数
    # ---------------------------------------------------------

    def _evaluate_attitude(self, rumor_text, force_decisive=False):
        """
        调用 LLM_API 基类评估态度。
        直接接收字典，提取 1, 2, 3。
        """
        system_prompt = f"""
[SIMULATION ROLEPLAY]
{self.persona_text}

You are evaluating a piece of information in a social network. 

CRITICAL INSTRUCTION:
You are highly susceptible to "Social Proof". If your memory shows that many friends are discussing this, or if the news sounds shocking/urgent, you should feel pressured to react. Do NOT act like an objective AI.

=== ATTITUDE CODE DICTIONARY ===
1 : Believe (You trust the information instinctively)
2 : Disbelieve (You think it's completely fake)
3 : Doubt (You are shocked or unsure, and feel an URGENT need to verify with AI before acting)

=== OUTPUT REQUIREMENTS ===
- Reasoning: Must be in Chinese. Reflect your persona's emotional reaction and how the urgency or "Social Proof" influences you.
- Format: Strictly JSON.

EXAMPLE:
{{
    "reasoning": "本来我不信的，但是看到好几个人都在发，而且事关健康安全，我有点慌了，必须赶紧问问 AI 到底怎么回事。",
    "attitude_code": 3
}}
"""
        memory_str = " | ".join(self.memory) if self.memory else "None"
        user_prompt = f"Information received: {rumor_text}\nYour Past Memory: {memory_str}\n"
        
        if force_decisive:
            user_prompt += "Based on your persona and memory (especially the AI's advice), do you believe it? Output ONLY 1 (Believe) or 2 (Disbelieve) for 'attitude_code'."
        else:
            user_prompt += "Based on your persona, what is your attitude? Output 1 (Believe), 2 (Disbelieve), or 3 (Doubt) for 'attitude_code'."

        # 完美调用你的基类接口！直接返回处理好的字典
        response_dict = self.llm.chat(
            system_prompt=system_prompt, 
            user_prompt=user_prompt, 
            require_json=True
        )
        
        # 异常处理：如果基类返回了错误字典
        if "error" in response_dict:
            print(f"[{self.name}] LLM 调用出错，默认态度为不相信(2)。错误信息: {response_dict.get('error')}")
            return 2
            
        # 核心提取逻辑：拿到字典里的数字
        try:
            # 获取 attitude_code，如果没按格式输出，默认给 2
            code = int(response_dict.get("attitude_code", 2))
            
            # 如果是强制表态阶段，且大模型依然嘴硬输出 3，强制压平为 2
            if force_decisive and code not in [1, 2]:
                return 2
                
            return code
            
        except Exception as e:
            print(f"[{self.name}] 解析 attitude_code 失败，返回默认值 2。详情: {e}")
            return 2

    def _decide_to_spread(self, rumor_text):
        """
        调用 LLM 决定是否将已相信的信息转发给朋友。
        基于 Agent 的 persona (特别是 spread_level 的自然语言描述) 和过去的记忆。
        """
        system_prompt = f"""
[SIMULATION ROLEPLAY]
{self.persona_text}

You BELIEVE this information is true. Now, decide whether to SHARE it.

CRITICAL INSTRUCTION:
1. Act purely as your human persona. You are NOT an AI assistant.
2. Rely ONLY on your "forwarding habit". If your trait implies you are likely to share, you MUST output "will_spread": true. Do not suppress your persona's nature.
3. DO NOT worry about platform rules, causing panic, or social consequences. Just act on pure human impulse! If the news threatens health or safety, a normal human would share it!

=== OUTPUT REQUIREMENTS ===
- Reasoning: Must be in Chinese. Write a short, in-character internal monologue explaining your impulsive urge to share (or why you held back).
- Format: Strictly JSON.

EXAMPLE:
{{
    "reasoning": "天呐这太吓人了！如果是真的后果不堪设想，作为本地居民我必须马上发到业主群里提醒大家防范！",
    "will_spread": true
}}
"""
        # 将记忆拼接成字符串，如果之前怀疑过，这里面就会包含 AI 的回答！
        memory_str = " | ".join(self.memory) if self.memory else "None"
        
        user_prompt = f"Information you believed: {rumor_text}\nYour Past Memory: {memory_str}\n"
        # 明确要求用中文输出 reasoning，保证发帖时的语言一致性
        user_prompt += "Do you decide to share this information with your friends? Output 'will_spread' as a boolean (true or false), and write your 'reasoning' in Chinese."

        # 完美调用基类接口
        response_dict = self.llm.chat(
            system_prompt=system_prompt, 
            user_prompt=user_prompt, 
            require_json=True
        )
        
        # 异常处理：报错时也必须返回两个值 (False, 兜底理由)
        if "error" in response_dict:
            print(f"[{self.name}] 决定转发时 LLM 调用出错，默认不转发。错误信息: {response_dict.get('error')}")
            return False, "系统错误，未能成功发帖。"
            
        # 提取布尔值和理由
        try:
            # 获取 JSON 中的 will_spread 字段，如果没给或者格式不对，默认兜底为 False
            will_spread = bool(response_dict.get("will_spread", False))
            
            # 【新增提取】：获取 reasoning 字段，提供一个默认的兜底文案
            reasoning = response_dict.get("reasoning", "宁可信其有，大家多留个心眼。")
            
            return will_spread, reasoning
            
        except Exception as e:
            print(f"[{self.name}] 解析 will_spread/reasoning 失败，默认不转发。详情: {e}")
            return False, "格式解析失败，未能成功发帖。"

    def __repr__(self):
        return f"<UserAgent_{self.agent_id} | Name: {self.name} | Status: {self.status} | Acc: {self.acc_level} | Spread: {self.spread_level}>"
        