import json
import time
import os
from user_agent import UserAgent
from database import KnowledgeDatabase

class Simulator:
    def __init__(self, network_json_path, agents_json_path, db_json_path, llm_engine, 
                 ai_mode=0, enable_ai_check=True, enable_confidence_warning=True,save_dir=".",info_type="Default"):
        """
        仿真调度器初始化。
        """
        self.network_json_path = network_json_path
        self.agents_json_path = agents_json_path
        self.db_json_path = db_json_path
        
        self.llm = llm_engine
        # 新增：把 ai_mode 接管过来
        self.ai_mode = ai_mode
        self.enable_ai_check = enable_ai_check
        self.enable_confidence_warning = enable_confidence_warning
        self.save_dir = save_dir
        self.info_type = info_type
        
        self.all_runs_data = []

    def _reset_environment(self):
        """
        每次新实验开始前：清空记忆、重置数据库、重新加载全新状态的 Agent。
        """
        # 1. 重新实例化一个干净的数据库
        self.db = KnowledgeDatabase(self.db_json_path, self.llm)
        
        # 2. 重新加载网络和 Agent
        self.agents_dict = {}
        with open(self.agents_json_path, 'r', encoding='utf-8') as f:
            agents_data = json.load(f)
        with open(self.network_json_path, 'r', encoding='utf-8') as f:
            network_data = json.load(f)
            
        for agent_id_str, persona in agents_data.items():
            friends = network_data.get(agent_id_str, [])
            agent = UserAgent(
                agent_id=int(agent_id_str),
                persona_data=persona,
                friends_list=friends,
                llm_engine=self.llm,
                ai_mode=self.ai_mode,  # 确保把模式传给 Agent
                enable_ai_check=self.enable_ai_check,
                enable_confidence_warning=self.enable_confidence_warning
            )
            self.agents_dict[agent_id_str] = agent
            
        # 3. 重置本轮时间戳和记录表
        self.current_step = 0
        self.history_data = []
        # 新增：专门记录传播边，用于 Gephi 可视化
        self.propagation_log = [] 

    def inject_rumor(self, rumor_text, target_ids):
        """
        T=0 时刻：向目标节点曝光信息。
        """
        for pid in target_ids:
            agent = self.agents_dict.get(str(pid))
            if agent:
                agent.has_received_rumor = True
                # 记录上帝视角的注入
                self.propagation_log.append({"step": 0, "source_id": "SEED", "target_id": str(pid)})
                print(f"[T=0 破局点] 谣言已推送给超级节点 {agent.name} (ID:{pid})，等待其自主决策...")
                
                # 【状态监听捕获】：为了记录零号病人扩散出的第一波人
                uninformed_before = {str(a.agent_id) for a in self.agents_dict.values() if not a.has_received_rumor}
                
                agent.decide_and_propagate(rumor_text, self.agents_dict, self.db, current_step=0)
                
                # 看看零号病人传给了谁
                for uid in list(uninformed_before):
                    if self.agents_dict[uid].has_received_rumor:
                        self.propagation_log.append({"step": 0, "source_id": str(pid), "target_id": uid})
                        uninformed_before.remove(uid)

    def step(self, rumor_text):
        """
        运行单个时间步：让所有刚刚收到谣言的人进行决策，并无感记录传播路径。
        """
        active_agents = [a for a in self.agents_dict.values() if a.status == "S" and a.has_received_rumor]
        
        for agent in active_agents:
            # 1. 记下在 TA 传播前，全网有哪些人还没收到信息
            uninformed_before = {str(a.agent_id) for a in self.agents_dict.values() if not a.has_received_rumor}
            
            # 2. 该 Agent 做出决策并可能触发传播
            agent.decide_and_propagate(rumor_text, self.agents_dict, self.db, current_step=self.current_step)
            
            # 3. 状态监听：看看哪些之前没收到信息的人，现在收到了，那就是当前这个 agent 传的！
            for uid in list(uninformed_before):
                if self.agents_dict[uid].has_received_rumor:
                    self.propagation_log.append({
                        "step": self.current_step,
                        "source_id": str(agent.agent_id),
                        "target_id": uid
                    })
                    uninformed_before.remove(uid)

    def _record_sir_data(self):
        """统计当前的 SIR 人数"""
        s_count = sum(1 for a in self.agents_dict.values() if a.status == "S")
        i_count = sum(1 for a in self.agents_dict.values() if a.status == "I")
        r_count = sum(1 for a in self.agents_dict.values() if a.status == "R")
        
        record = {"step": self.current_step, "S": s_count, "I": i_count, "R": r_count}
        self.history_data.append(record)
        print(f"  -> T={self.current_step} | 易感(S):{s_count} | 感染(I):{i_count} | 免疫(R):{r_count}")
        return s_count, i_count, r_count

    def _export_run_results(self, run_idx):
        """
        终极导出器：将本轮实验的 4 个维度的切面数据全部保存。
        """
        mode_names = {0: "Baseline", 1: "DumbAI", 2: "SeamfulAI", 3: "SmartAI"}
        exp_name = mode_names.get(self.ai_mode, "UnknownAI")
        base_filename = f"{self.info_type}_{exp_name}_run{run_idx}"
        
        print(f"\n💾 正在生成【{exp_name}】模式的数据包...")

        # 1. 导出 Agent 记忆内心戏
        log_data = {}
        for agent_id, agent in self.agents_dict.items():
            log_data[f"Agent_{agent_id}_{agent.name}"] = {
                "final_status": agent.status,
                "attitude_code": agent.attitude,
                "memory": agent.memory
            }

        memory_path = os.path.join(self.save_dir, f"memory_{base_filename}.json")
        with open(memory_path, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, ensure_ascii=False, indent=4)
            
        # 2. 导出 SIR 曲线数据 (Excel 画图用)
        sir_path = os.path.join(self.save_dir, f"sir_{base_filename}.json")
        with open(sir_path, 'w', encoding='utf-8') as f:
            json.dump(self.history_data, f, ensure_ascii=False, indent=4)
            
        # 3. 导出传播连线边集 (Gephi 动态网络图用)
        prop_path = os.path.join(self.save_dir, f"propagation_{base_filename}.json")
        with open(prop_path, 'w', encoding='utf-8') as f:
            json.dump(self.propagation_log, f, ensure_ascii=False, indent=4)
            
        # 4. 导出被污染后的哈布斯堡数据库（修复：使用正确的保存路径）
        if hasattr(self.db, 'export_database'):
            db_path = os.path.join(self.save_dir, f"database_{base_filename}.json")
            self.db.export_database(db_path)
            
        print(f"✅ 数据包保存完毕！文件前缀: {base_filename}")

    def run_experiments(self, rumor_text, patient_zero_ids, num_runs=1, max_steps=15):
        """主控接口"""
        print(f"\n==================================================")
        mode_names = {0: "Baseline", 1: "DumbAI", 2: "SeamfulAI", 3: "SmartAI"}
        print(f"🚀 启动仿真 | 模式: {mode_names.get(self.ai_mode)} | 总次数: {num_runs}")
        print(f"==================================================\n")
        
        for run_idx in range(num_runs):
            print(f"\n--- 正在执行第 {run_idx + 1}/{num_runs} 次模拟 ---")
            
            self._reset_environment()
            self.inject_rumor(rumor_text, patient_zero_ids)
            self._record_sir_data() 
            
            for t in range(1, max_steps + 1):
                self.current_step = t
                self.step(rumor_text)
                self._record_sir_data()
                
                # 稳定态判定
                if not any(a.status == "S" and a.has_received_rumor for a in self.agents_dict.values()):
                    print(f"✅ 网络已达稳定态，没有新增传播，提前结束本轮。")
                    break
            
            # 使用全新的终极导出器替换原来的导出函数
            self._export_run_results(run_idx + 1)
            self.all_runs_data.append(self.history_data)
            
        return self.all_runs_data