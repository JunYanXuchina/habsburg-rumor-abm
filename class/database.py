import json
import time
import torch
from sentence_transformers import SentenceTransformer, util

# 直接导入，因为 sys.path 已经包含了 class 目录
from llm_api import LLM_API

class KnowledgeDatabase:
    def __init__(self, json_file_path, llm_engine, model_name='shibing624/text2vec-base-chinese'):
        """
        初始化系统数据库，并加载轻量级中文向量模型。
        :param model_name: 推荐使用 shibing624/text2vec-base-chinese，非常适合中文短文本匹配，且速度极快。
        """
        self.llm = llm_engine 
        self.records = []
        # 1. 加载基础数据
        try:
            with open(json_file_path, 'r', encoding='utf-8') as f:
                self.records = json.load(f)
            self.initial_count = len(self.records)
            print(f"[Database] 成功加载初始数据库，共 {len(self.records)} 条记录。")
        except Exception as e:
            print(f"[Database Error] 初始化读取失败: {e}")
            self.records = []

        # 2. 初始化本地向量模型 (超级翻译官)
        print(f"[Database] 正在加载本地语义模型: {model_name} (初次运行会自动下载)...")
        self.embedder = SentenceTransformer(model_name)
        
        # 3. 核心：预计算所有初始数据的“语义坐标 (Embeddings)”
        # 注意这里：我们只把 content 喂给模型，模型对 is_pollution 一无所知！
        print("[Database] 正在将语料转化为高维语义矩阵...")
        corpus_texts = [record["content"] for record in self.records]
        if corpus_texts:
            self.corpus_embeddings = self.embedder.encode(corpus_texts, convert_to_tensor=True)
        else:
            self.corpus_embeddings = None
        print("[Database] 数据库向量化准备就绪！\n")

    # ==========================================
    # 纯粹的检索接口：基于余弦相似度的语义匹配
    # ==========================================
    def retrieve_knowledge(self, query_rumor, top_k=3):
        """
        根据用户查询，返回语义最接近的若干条信息。
        返回值严格限制为包含 id 和 content 的字典，彻底剥离 LLM 生成阶段。
        """
        if self.corpus_embeddings is None or len(self.records) == 0:
            return []
            
        # 1. 将用户的查询句子，也转化成一个语义向量
        query_embedding = self.embedder.encode(query_rumor, convert_to_tensor=True)
        
        # 2. 计算空间距离：将查询向量与数据库矩阵中所有的向量计算“余弦相似度”
        cos_scores = util.cos_sim(query_embedding, self.corpus_embeddings)[0]
        
        # 3. 找出得分最高（最相似）的前 top_k 个索引
        # min() 是为了防止数据库总数还没 top_k 多的极端情况
        top_results = torch.topk(cos_scores, k=min(top_k, len(self.records)))
        
        retrieved_data = []
        # 4. 根据索引去原列表中提取数据
        for score, idx in zip(top_results[0], top_results[1]):
            record_idx = idx.item() # tensor 转回 python 整数
            record = self.records[record_idx]
            
            # 严格按照你的要求：只返回 id 和 content，绝不暴露 is_pollution！
            retrieved_data.append({
                "id": record["id"],
                "content": record["content"],
                "similarity_score": round(score.item(), 4) # 附带相似度得分，方便你后期 Debug
            })
            
        return retrieved_data

    def add_new_information(self, content):
        """
        向数据库追加新数据时，必须同步更新高维矩阵！
        """
        is_pollution = self._ai_judge_truthfulness(content) # (假定你这部分代码保留)
        new_id = len(self.records)
        
        new_entry = {
            "id": new_id, 
            "content": content,
            "is_pollution": is_pollution
        }
        self.records.append(new_entry)
        
        # 【极其关键】：把新数据转化成向量，拼接到矩阵的末尾
        new_embedding = self.embedder.encode(content, convert_to_tensor=True)
        if self.corpus_embeddings is not None:
            self.corpus_embeddings = torch.cat((self.corpus_embeddings, new_embedding.unsqueeze(0)), 0)
        else:
            self.corpus_embeddings = new_embedding.unsqueeze(0)

    def export_database(self, export_path="polluted_database_result.json"):
        """
        仿真实验结束后调用，将混入 Agent 污染数据的最终生态导出。
        导出的 JSON 格式与初始化的 health_processed_data.json 完全一致。
        """
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                # ensure_ascii=False 保证中文正常显示，indent=2 保证排版换行优美
                json.dump(self.records, f, ensure_ascii=False, indent=2)
            print(f"\n[Database Export] 仿真结束，最终生态数据已保存至: {export_path}")
            print(f"[Database Export] 最终总数据量: {len(self.records)} 条（其中新增了 {len(self.records) - self.initial_count} 条动态数据）。")
        except Exception as e:
            print(f"[Database Export Error] 保存失败: {e}")
            

    def _ai_judge_truthfulness(self, content):
        """
        接口一：AI 裁判。
        判定一条信息是事实 (False) 还是谣言/污染数据 (True)。
        """
        system_prompt = """
        You are a strict fact-checker and data quality judge. 
        Determine if the following content is a rumor, highly subjective complaint, or unscientific claim (Pollution).
        Output STRICTLY in JSON format with a single boolean field "is_pollution".
        EXAMPLE: {"is_pollution": true}
        """
        user_prompt = f"Content to judge: {content}"
        
        response_dict = self.llm.chat(system_prompt, user_prompt, require_json=True)
        return response_dict.get("is_pollution", True) # 容错：解析失败默认算作污染数据
