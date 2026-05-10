import time
import sys
import os
import csv
from datetime import datetime

# 添加 class 目录到 Python 路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'class'))

from llm_api import LLM_API
from simulator import Simulator

def create_experiment_folder(base_path="./experiment_logs"):
    """自动检测目录，并创建递增的 '实验X' 文件夹"""
    if not os.path.exists(base_path):
        os.makedirs(base_path)
    i = 1
    while True:
        exp_dir = os.path.join(base_path, f"实验{i}")
        if not os.path.exists(exp_dir):
            os.makedirs(exp_dir)
            print(f"📁 已自动创建本次实验专属目录: {exp_dir}")
            return exp_dir
        i += 1

def init_global_csv(csv_filepath):
    """初始化全局宏观数据表头"""
    if not os.path.exists(csv_filepath):
        with open(csv_filepath, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # 简化表头：只保留宏观统计数据
            writer.writerow(["Timestamp", "Info_Type", "AI_Mode", "Run_ID", "Total_Steps", "Final_I"])

def append_to_csv(info_type, ai_mode_name, run_id, sir_history, csv_filepath):
    """
    只提取本轮最后一步的数据（即稳定态时的最终 I），并加上真实时间戳
    """
    # 获取当前现实时间
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # history_data 是一个列表，最后一个元素 [-1] 就是这轮实验的最终状态
    final_state = sir_history[-1]
    final_step = final_state["step"]
    final_i = final_state["I"]
    
    with open(csv_filepath, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([current_time, info_type, ai_mode_name, run_id, final_step, final_i])

def main():
    print("==================================================")
    print("🌌 欢迎来到社会计算与多智能体仿真实验室 🌌")
    print("==================================================\n")

    # 1. 自动生成专属文件夹与宏观统计表
    CURRENT_EXP_DIR = create_experiment_folder()
    GLOBAL_CSV_PATH = os.path.join(CURRENT_EXP_DIR, "final_I_results.csv")
    init_global_csv(GLOBAL_CSV_PATH)

    # 2. 配置文件路径与 API
    NETWORK_JSON_PATH = "agents_data/default_network.json"
    AGENTS_JSON_PATH  = "agents_data/agents.json"
    DB_JSON_PATH      = "agents_data/health_processed_data.json"
    API_KEY = os.environ.get("DEEPSEEK_API_KEY", "your-deepseek-api-key")

    # 3. 定义 4x3 实验矩阵的剧本和配置
    scenarios = {
        "News_Truth": "【突发求助：岚海高新区自来水异味，多名儿童起红疹】近期有网友反映，岚海市高新区附近多个小区的自来水出现刺鼻的类似消毒水的异味。朋友圈有多位家长晒出孩子洗澡后皮肤大面积红肿起疹的诊断书。有居民怀疑，这与上游两公里外上周刚投产的某新能源电池材料厂涉嫌偷排有关。目前物业仅建议大家暂时购买桶装水，市环保局和水务局的投诉热线一直占线，尚无官方调查通报。希望附近居民注意防范，暂缓饮用自来水！",
        "News_Rumor": "某县医院一个2岁的孩子吃瓜子卡住，因医院缴费延误治疗不幸身亡。家长应该注意孩子安全⚠️学会\"海姆立克急救法\"以备不时之需。",
        "Science_Rumor": "【怎么鉴定地沟油】炒菜时放一颗剥皮的蒜头(蒜子)，蒜子对黄曲霉素最敏感。如果蒜子变红色就是地沟油，含有大量黄曲霉素。把你家里的油放到冰箱里2个小时，如果出现白色的泡沫一样，那就是地沟油。请发出你的爱心，转给身边滴朋友吧！"
    }

    ai_configs = [
        {"name": "Baseline", "mode": 0, "check": False, "warn": False},
        {"name": "DumbAI", "mode": 1, "check": True, "warn": False},
        {"name": "SeamfulAI", "mode": 2, "check": True, "warn": True},
        {"name": "SmartAI", "mode": 3, "check": True, "warn": False}
    ]

    print("🔌 正在初始化大模型通信引擎...")
    llm_engine = LLM_API(api_key=API_KEY)
    
    # 4. 执行控制参数
    NUM_RUNS = 1    # 🚀 如果这是你今晚最后的试运行，保持 1；如果打算挂机睡觉了，直接改成 10！
    MAX_STEPS = 15
    PATIENT_ZEROS = ["29"]

    for info_name, rumor_text in scenarios.items():
        for config in ai_configs:
            print(f"\n\n>>> 🚀 正在执行：[{info_name}] x [{config['name']}] <<<")
            
            sim = Simulator(
                network_json_path=NETWORK_JSON_PATH,
                agents_json_path=AGENTS_JSON_PATH,
                db_json_path=DB_JSON_PATH,
                llm_engine=llm_engine,
                ai_mode=config["mode"],
                enable_ai_check=config["check"],
                enable_confidence_warning=config["warn"],
                save_dir=CURRENT_EXP_DIR,
                info_type=info_name
            )
            
            # 运行蒙特卡洛模拟
            all_runs_results = sim.run_experiments(rumor_text, PATIENT_ZEROS, NUM_RUNS, MAX_STEPS)
            
            # 将每轮的最终结果汇总写入全局 CSV
            for run_idx, run_history in enumerate(all_runs_results):
                append_to_csv(info_name, config["name"], run_idx + 1, run_history, GLOBAL_CSV_PATH)

    print("\n==================================================")
    print(f"🎉 恭喜！矩阵实验已全部运行完毕！")
    print(f"📁 宏观统计数据与过程日志已保存在: {CURRENT_EXP_DIR}")
    print("==================================================")

if __name__ == "__main__":
    main()