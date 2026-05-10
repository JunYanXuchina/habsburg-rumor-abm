#!/usr/bin/env python3
"""
验证生成的网络是否符合 ER 随机网络特征
"""

import json
import statistics
from collections import Counter

# 加载新生成的网络数据
with open('default_network.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

network_graph = data['network_graph']
num_agents = data['num_agents']

# 计算每个节点的度
degrees = {}
for node, neighbors in network_graph.items():
    node_id = int(node)
    # 去重并排除自环
    unique_neighbors = set()
    for neighbor in neighbors:
        if neighbor != node_id:  # 排除自环
            unique_neighbors.add(neighbor)
    degrees[node_id] = len(unique_neighbors)

# 计算网络统计量
degree_values = list(degrees.values())
total_nodes = len(degrees)
total_edges = sum(degree_values) // 2  # 因为每条边被计算两次
avg_degree = statistics.mean(degree_values)
max_degree = max(degree_values)
min_degree = min(degree_values)
std_degree = statistics.stdev(degree_values) if len(degree_values) > 1 else 0

# 计算度分布
degree_distribution = Counter(degree_values)
sorted_degrees = sorted(degree_distribution.items())

# 计算 ER 随机网络的理论期望
theoretical_p = (2 * total_edges) / (total_nodes * (total_nodes - 1))

print("=== 新生成网络验证分析 ===")
print(f"节点数: {total_nodes}")
print(f"边数: {total_edges}")
print(f"平均度: {avg_degree:.2f}")
print(f"最大度: {max_degree}")
print(f"最小度: {min_degree}")
print(f"度标准差: {std_degree:.2f}")
print(f"ER 网络理论边概率 p: {theoretical_p:.4f}")

print("\n=== 度分布 ===")
for degree, count in sorted_degrees:
    percentage = (count / total_nodes) * 100
    print(f"度 {degree}: {count} 个节点 ({percentage:.1f}%)")

# 分析是否为 ER 随机网络
print("\n=== ER 随机网络判断 ===")

# 1. 检查是否为简单图（无自环、无重复边）
has_self_loops = False
for node, neighbors in network_graph.items():
    node_id = int(node)
    if node_id in neighbors:
        has_self_loops = True
        break

print(f"是否有自环: {'是' if has_self_loops else '否'}")

# 2. 检查度分布是否符合泊松分布特征
# ER 网络的度分布服从泊松分布，方差接近均值的平方根
poisson_like = abs(std_degree - statistics.sqrt(avg_degree)) < 1.5
print(f"度分布是否接近泊松分布: {'是' if poisson_like else '否'}")
print(f"  解释: 泊松分布的方差应接近均值平方根 {statistics.sqrt(avg_degree):.2f}，当前方差为 {std_degree:.2f}")

# 3. 检查度序列是否符合 ER 网络特征
# ER 网络通常不会有特别极端的度值（如 hubs）
max_degree_ratio = max_degree / avg_degree if avg_degree > 0 else 0
print(f"最大度与平均度的比值: {max_degree_ratio:.2f}")
print(f"  解释: ER 网络中该比值通常在 2-3 左右，过大可能表示存在 hub")

# 4. 检查链接概率是否在指定范围内
p_in_range = 0.05 <= theoretical_p <= 0.1
print(f"链接概率是否在 0.05-0.1 范围内: {'是' if p_in_range else '否'}")

# 5. 检查是否有孤立节点
isolated_nodes = sum(1 for degree in degree_values if degree == 0)
print(f"孤立节点数量: {isolated_nodes}")

# 6. 综合判断
is_er_like = (not has_self_loops and 
             poisson_like and 
             max_degree_ratio < 3.5 and 
             p_in_range)

print(f"\n=== 结论 ===")
if is_er_like:
    print("✅ 该网络符合 ER 随机网络的特征")
    print(f"  - 无自环")
    print(f"  - 度分布接近泊松分布")
    print(f"  - 无明显的 hub 节点")
    print(f"  - 边概率 p = {theoretical_p:.4f}，在指定范围内")
    print(f"  - 孤立节点数量: {isolated_nodes} (在 ER 网络中可能出现)")
else:
    print("❌ 该网络不完全符合 ER 随机网络的特征")
    if has_self_loops:
        print("  - 存在自环")
    if not poisson_like:
        print("  - 度分布不符合泊松分布")
    if max_degree_ratio >= 3.5:
        print("  - 存在明显的 hub 节点")
    if not p_in_range:
        print(f"  - 边概率 {theoretical_p:.4f} 不在指定范围内")

print("\n=== 网络连通性分析 ===")
print("邻接表示例:")
for i in range(min(10, total_nodes)):
    neighbors = network_graph.get(str(i), [])
    print(f"  节点 {i}: 邻居 {sorted(neighbors)}")

print(f"\n=== 生成参数验证 ===")
print(f"目标参数: 30个节点，链接概率 0.05-0.1")
print(f"实际生成: {total_nodes}个节点，链接概率 {theoretical_p:.4f}")
print(f"验证结果: {'✅ 符合要求' if p_in_range and total_nodes == 30 else '❌ 不符合要求'}")