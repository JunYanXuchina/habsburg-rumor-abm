#!/usr/bin/env python3
"""
ER 随机图生成器
生成 30 个节点的随机网络，链接概率在 0.05-0.1 之间
"""

import json
import random
from typing import Dict, List


def create_er_random_graph(n: int = 30, p_min: float = 0.05, p_max: float = 0.1) -> Dict[int, List[int]]:
    """
    创建 ER 随机图
    
    Args:
        n: 节点数量 (默认 30)
        p_min: 最小链接概率 (默认 0.05)
        p_max: 最大链接概率 (默认 0.1)
        
    Returns:
        邻接表字典，键为节点ID，值为邻居节点列表
    """
    # 验证参数
    if n <= 0:
        raise ValueError("节点数量必须大于0")
    if not (0 <= p_min <= p_max <= 1):
        raise ValueError("链接概率必须在 [0,1] 范围内，且 p_min <= p_max")
    
    # 随机选择链接概率
    p = random.uniform(p_min, p_max)
    print(f"使用链接概率: p = {p:.4f}")
    
    # 初始化邻接表
    adjacency_list: Dict[int, List[int]] = {i: [] for i in range(n)}
    
    # 生成 ER 随机图
    for i in range(n):
        for j in range(i + 1, n):  # 避免重复和自环
            if random.random() < p:
                # 添加双向连接
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)
    
    return adjacency_list


def calculate_network_statistics(adjacency_list: Dict[int, List[int]]) -> Dict:
    """计算网络统计信息"""
    n = len(adjacency_list)
    
    # 计算每个节点的度
    degrees = [len(neighbors) for neighbors in adjacency_list.values()]
    total_edges = sum(degrees) // 2  # 每条边被计算两次
    
    # 计算理论边概率
    theoretical_p = (2 * total_edges) / (n * (n - 1)) if n > 1 else 0
    
    return {
        "num_nodes": n,
        "num_edges": total_edges,
        "avg_degree": sum(degrees) / n if n > 0 else 0,
        "min_degree": min(degrees) if degrees else 0,
        "max_degree": max(degrees) if degrees else 0,
        "theoretical_p": theoretical_p
    }


def generate_agent_info(n: int = 30) -> List[Dict]:
    """
    生成智能体信息列表
    根据 agents.json 中的格式生成基本用户信息
    """
    agent_info = []
    
    # 基本职业列表
    jobs = ["学生", "教师", "工程师", "医生", "设计师", "程序员", "销售", "经理", "自由职业者"]
    traits_list = ["普通用户", "活跃用户", "谨慎用户", "好奇用户", "社交达人"]
    
    for i in range(n):
        agent = {
            "id": i,
            "name": f"用户{i}",
            "age": random.randint(20, 50),
            "job": random.choice(jobs),
            "traits": [random.choice(traits_list)],
            "accept_rumor_level": random.randint(1, 4),  # 1-4 级
            "spread_rumor_level": random.randint(1, 3)   # 1-3 级
        }
        agent_info.append(agent)
    
    return agent_info


def save_network_to_json(adjacency_list: Dict[int, List[int]], agent_info: List[Dict], 
                        filename: str = "default_network.json") -> None:
    """
    将网络保存为 JSON 文件
    
    Args:
        adjacency_list: 邻接表
        agent_info: 智能体信息列表
        filename: 输出文件名
    """
    # 转换邻接表格式（键为字符串）
    network_graph = {str(k): v for k, v in adjacency_list.items()}
    
    # 构建完整的数据结构
    network_data = {
        "num_agents": len(adjacency_list),
        "network_graph": network_graph,
        "agent_info": agent_info
    }
    
    # 保存到文件
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(network_data, f, ensure_ascii=False, indent=2)
    
    print(f"网络数据已保存到 {filename}")


def main():
    """主函数"""
    print("=== ER 随机图生成器 ===")
    print("参数设置:")
    print("  - 节点数量: 30 (ID: 0-29)")
    print("  - 链接概率范围: 0.05-0.1")
    print()
    
    # 1. 创建 ER 随机图
    print("步骤 1: 生成 ER 随机图...")
    adjacency_list = create_er_random_graph(n=30, p_min=0.05, p_max=0.1)
    
    # 2. 计算网络统计信息
    print("步骤 2: 计算网络统计信息...")
    stats = calculate_network_statistics(adjacency_list)
    
    print("网络统计信息:")
    print(f"  - 节点数: {stats['num_nodes']}")
    print(f"  - 边数: {stats['num_edges']}")
    print(f"  - 平均度: {stats['avg_degree']:.2f}")
    print(f"  - 最小度: {stats['min_degree']}")
    print(f"  - 最大度: {stats['max_degree']}")
    print(f"  - 理论边概率: {stats['theoretical_p']:.4f}")
    print()
    
    # 3. 生成智能体信息
    print("步骤 3: 生成智能体信息...")
    agent_info = generate_agent_info(n=30)
    
    # 4. 保存到文件
    print("步骤 4: 保存到文件...")
    save_network_to_json(adjacency_list, agent_info)
    
    print()
    print("=== 生成完成 ===")
    print("文件格式说明:")
    print("  - network_graph: 邻接表格式，键为字符串形式的节点ID")
    print("  - agent_info: 每个智能体的详细信息")
    print("  - num_agents: 智能体总数")
    
    # 显示邻接表示例
    print("\n邻接表示例 (前5个节点):")
    for i in range(min(5, len(adjacency_list))):
        neighbors = adjacency_list[i]
        print(f"  节点 {i}: 邻居 {sorted(neighbors)}")


if __name__ == "__main__":
    main()