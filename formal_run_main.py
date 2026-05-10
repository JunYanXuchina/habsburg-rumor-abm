import time
import sys
import os
import csv
from datetime import datetime

# 添加 class 目录到 Python 路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'class'))

from llm_api import LLM_API
from simulator import Simulator

def main():
    print("==================================================")
    print("🌙 正在启动凌晨自动化模拟：120 场平行宇宙演化 🌙")
    print("==================================================\n")

    # 1. 配置路径
    BASE_LOG_PATH = "./experiment_logs"
    NETWORK_JSON_PATH = "agents_data/default_network.json"
    AGENTS_JSON_PATH  = "agents_data/agents.json"
    DB_JSON_PATH      = "agents_data/health_processed_data.json"
    API_KEY = os.environ.get("DEEPSEEK_API_KEY", "your-deepseek-api-key")

    # 2. 创建专属实验目录
    timestamp_str = datetime.now().strftime("%m%d_%H%M")
    CURRENT_EXP_DIR = os.path.join(BASE_LOG_PATH, f"最终生产实验_{timestamp_str}")
    if not os.path.exists(CURRENT_EXP_DIR):
        os.makedirs(CURRENT_EXP_DIR)
    
    GLOBAL_CSV_PATH = os.path.join(CURRENT_EXP_DIR, "final_I_results.csv")
    
    # 初始化 CSV
    with open(GLOBAL_CSV_PATH, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Info_Type", "AI_Mode", "Run_ID", "Total_Steps", "Final_I"])

    # 3. 定义 4x3 矩阵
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

    llm_engine = LLM_API(api_key=API_KEY)
    
    # 🚀 设定核心参数：10 次模拟
    NUM_RUNS = 10 
    MAX_STEPS = 15
    PATIENT_ZEROS = ["29"]

    total_start_time = time.time()

    for info_name, rumor_text in scenarios.items():
        for config in ai_configs:

            # ==========================================
            # 🚀 物理断点续传补丁：精准跳过已完成的任务
            # ==========================================
            if info_name == "News_Truth":
                continue  # 跳过整个 News_Truth
            
            if info_name == "News_Rumor" and config["name"] == "Baseline":
                continue  # 只跳过 News_Rumor 的 Baseline
            # ==========================================

            print(f"\n>>> [进度更新] 正在处理: {info_name} | 模式: {config['name']} <<<")
            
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
            
            # 运行 10 次模拟
            all_runs_results = sim.run_experiments(rumor_text, PATIENT_ZEROS, NUM_RUNS, MAX_STEPS)
            
            # 实时保存结果到 CSV
            with open(GLOBAL_CSV_PATH, mode='a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                for idx, history in enumerate(all_runs_results):
                    final_state = history[-1]
                    writer.writerow([
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        info_name,
                        config["name"],
                        idx + 1,
                        final_state["step"],
                        final_state["I"]
                    ])
            print(f"✅ {config['name']} 组的 10 次平行宇宙演化已记录完毕。")

    total_end_time = time.time()
    duration = (total_end_time - total_start_time) / 3600
    
    print("\n==================================================")
    print(f"🎉 任务圆满完成！")
    print(f"⏱️ 总耗时: {duration:.2f} 小时")
    print(f"📁 结果文件夹: {CURRENT_EXP_DIR}")
    print("😴 现在你可以安心睡觉了，醒来就是数据大师！")
    print("==================================================")

if __name__ == "__main__":
    main()