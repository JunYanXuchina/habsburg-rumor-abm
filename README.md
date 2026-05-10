# LLM-ABM Rumor Propagation Simulation

> Large Language Model-driven Agent-Based Model for studying rumor propagation dynamics under different AI fact-checking strategies.

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## Overview

This project implements a **multi-agent simulation** where 30 LLM-driven agents interact in a social network. Each agent is a "digital human" with personality and memory — it independently decides whether to believe, doubt, or reject incoming information via real LLM calls, rather than hardcoded probability rules.

The experiment follows a 4×3 factorial design: **4 AI fact-checking strategies** × **3 information scenarios**, with Monte Carlo simulation.

> **Note on Scope**: This repository contains the **implementation framework only** — core class design, simulation pipeline, and agent architecture. Experimental findings, statistical results, and theoretical conclusions are not included. For research discussions, please contact the author directly.

---

## Architecture

### Core Classes

| Class | Responsibility |
|-------|---------------|
| `LLM_API` | OpenAI-compatible LLM interface (DeepSeek), JSON Mode forced output, error recovery |
| `KnowledgeDatabase` | Semantic vector embeddings (SentenceTransformer), cosine-similarity top-K retrieval, dynamic matrix update for new posts |
| `UserAgent` | SIR state machine, persona-driven attitude evaluation, AI fact-checking, spread decision, post-to-database |
| `Simulator` | Environment lifecycle, patient-zero injection, time-step propagation, equilibrium detection, multi-dimensional data export |

### Class Diagram

![UML Class Diagram](pic/UML%E7%B1%BB%E5%9B%BE.png)

### Agent State Machine

Each agent follows the SIR (Susceptible-Infected-Recovered) model, augmented with an AI verification loop:

```
                    ┌─────────────────────────────────┐
                    │         Agent receives info       │
                    └────────────┬────────────────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │  Evaluate attitude (LLM) │
                    │  based on persona+memory │
                    └────────────┬───────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                  │
              ▼                  ▼                  ▼
        Believe(1)          Disbelieve(2)        Doubt(3)
              │                  │                  │
              ▼                  ▼                  ▼
         Status = I         Status = R       Query AI via
              │                                  │
              ▼                         KnowledgeDatabase
      Decide to spread?                        │
      (LLM, persona-driven)         ┌──────────┴──────────┐
         │         │                │                      │
         ▼         ▼                ▼                      ▼
       Yes        No         AI responds            AI responds
         │         │         (mode-dependent)       (mode-dependent)
         ▼         ▼                │                      │
    Forward to   Stay I             ▼                      ▼
    neighbors    silently     Re-evaluate            Re-evaluate
    + post to                  (forced decision)     (forced decision)
    database                        │                      │
         │                   ┌──────┴──────┐        ┌──────┴──────┐
         ▼                   ▼             ▼        ▼             ▼
    Neighbors             Believe        Reject   Believe        Reject
    receive                 (I)           (R)       (I)           (R)
```

### Propagation Flow

![Propagation Flow Diagram](pic/%E4%BC%A0%E6%92%AD%E6%B5%81%E7%A8%8B%E5%9B%BE.png)

1. **Reach** — Agent A forwards information → Agent B receives it
2. **Initial Evaluation** — Agent B evaluates attitude via LLM (persona + memory)
3. **Verification** *(if Doubt)* — Agent B queries KnowledgeDatabase; DB returns top-K semantically similar texts; AI generates response based on `ai_mode`
4. **Re-decision** — Agent B re-evaluates with AI's response → Believe or Reject
5. **Propagation** *(if Believe + decides to spread)* — Agent B infects neighbors + writes opinion to public database, creating endogenous data pollution

---

## Experiment Design

### AI Fact-Checking Modes

| Mode | Logic | Real-World Analog |
|------|-------|-------------------|
| **Baseline** | No AI verification; pure social network propagation | Traditional social media |
| **DumbAI** | Blindly trusts RAG database; fakes authoritative tone | Unaligned / polluted RAG |
| **SeamfulAI** | Retrieves from DB but discloses confidence level & uncertainty | Explainable AI (XAI) |
| **SmartAI** | Uses world knowledge; requires official sources for verification | Current aligned models |

### Information Scenarios

| Scenario | Characteristic |
|----------|---------------|
| Science Rumor | Refutable by basic scientific knowledge |
| News Rumor | Emotion-driven narrative; lacks official source |
| True News | Real grassroots appeal; no authority endorsement |

### Network

- **Topology**: Erdős-Rényi random graph
- **Nodes**: 30 agents with heterogeneous personas (age, occupation, personality, rumor susceptibility)
- **Edge probability**: p ∈ [0.05, 0.1]

---

## Project Structure

```
.
├── .env.example                    # Environment variable template
├── run_main.py                     # Interactive experiment entry
├── formal_run_main.py              # Batch production entry
├── class/
│   ├── llm_api.py                  # LLM API wrapper (DeepSeek)
│   ├── database.py                 # Semantic vector database
│   ├── user_agent.py               # LLM-driven user agent
│   └── simulator.py                # Simulation orchestrator
├── helper/
│   ├── create_network.py           # ER random graph generator
│   └── swap_columns.py             # CSV column swapper
├── agents_data/
│   ├── agents.json                 # 30 agent personas
│   ├── default_network.json        # Network topology
│   └── health_processed_data.json  # Rumor knowledge base
└── test/
    ├── check_deps.py
    ├── test_import.py
    ├── simple_test.py
    ├── debug_import.py
    ├── llm_api_test.py
    └── verify_network.py
```

---

## Installation

**Prerequisites**: Python 3.10+, [DeepSeek API key](https://platform.deepseek.com)

```bash
git clone https://github.com/JunYanXuchina/habsburg-rumor-abm.git
cd habsburg-rumor-abm
pip install -r requirements.txt
cp .env.example .env   # Edit .env and add your DEEPSEEK_API_KEY
```

### Requirements

```
openai>=1.0.0
torch>=2.0.0
sentence-transformers>=2.2.0
```

---

## Usage

```bash
# Quick dependency check
python test/check_deps.py

# Interactive run (12 simulations)
python run_main.py

# Full batch run (120 simulations)
python formal_run_main.py

# Generate a new random network
python helper/create_network.py
```

Results are saved under `./experiment_logs/` and include:
- Agent memory logs (internal reasoning per agent per step)
- SIR curve data (S/I/R counts per time step)
- Propagation edge sets (Gephi-compatible directed graph)
- Final database snapshot (polluted knowledge base after simulation)

---

## License

MIT License — see [LICENSE](LICENSE).

---

## Acknowledgments

This project was inspired by and benefited from:

- [Hudayday/rumors-in-multi-agent](https://github.com/Hudayday/rumors-in-multi-agent) — Simulating Rumor Spreading in Social Networks using LLM Agents (WMAC 2025, AAAI 2025 Workshop), and the underlying [MIT-REALM](https://yongchao98.github.io/MIT-REALM-Multi-Robot/) multi-agent simulation framework

---

---

## 中文版

# LLM-ABM 谣言传播仿真

> 基于大语言模型的多智能体仿真（LLM-ABM），研究不同 AI 信息核查策略下的谣言传播动态。

> **范围说明**：本仓库仅包含**实现框架**——核心类设计、仿真流程与智能体架构。实验发现、统计结果与理论结论未收录于此。如需学术讨论，请联系作者。

## 项目概述

本项目构建了一个 **30 人 LLM 驱动社交网络仿真系统**。每个 Agent 是一个有性格、有记忆、会推理的"数字人"——接收到信息后，结合自身人设，通过真实 LLM 调用独立决策：相信、怀疑或拒绝。

实验采用 4×3 双因素设计：**4 种 AI 核查策略** × **3 种信息场景**，配合蒙特卡洛模拟。

## 核心类设计

| 类 | 职责 |
|---|------|
| `LLM_API` | 封装 DeepSeek API（OpenAI 兼容接口），强制 JSON Mode 输出，异常容错 |
| `KnowledgeDatabase` | 基于 SentenceTransformer 的语义向量矩阵，余弦相似度 Top-K 检索，动态拼接新数据 |
| `UserAgent` | SIR 状态机，结合人设+记忆调用 LLM 评估态度，向 AI 发起核查，决策是否转发，发帖写入公共数据库 |
| `Simulator` | 每轮实验前重置环境，零号病人注入信息，推动时间步演进，稳定态检测，四维数据切片导出 |

## Agent 状态机与传播流程

```
收到信息 → 初筛评估态度（LLM + 性格 + 记忆）
  ├── 相信(1) → 状态变为 I → 决策是否转发 → 感染邻居 + 发帖污染数据库
  ├── 不信(2) → 状态变为 R → 终止
  └── 怀疑(3) → 向 KnowledgeDatabase 发起语义检索
                    ↓
              AI 根据 ai_mode 生成核查结论
                    ↓
              强制再评估 → 相信(I) or 不信(R)
```

每一步 Agent 的发帖观点都会动态写入公共数据库，形成内源性信息污染循环——后续检索者会检索到已被污染的记录，影响其判断。

## 四种 AI 核查模式

| 模式 | 核心逻辑 | 现实对应 |
|------|---------|---------|
| **Baseline** | 无 AI 核查，纯社交网络传播 | 传统社交媒体 |
| **DumbAI** | 绝对盲从 RAG 检索结果，伪装权威口吻 | 未对齐的污染 RAG |
| **SeamfulAI** | 检索数据库但暴露置信度与不确定性 | 可解释 AI（XAI） |
| **SmartAI** | 引入世界知识，强对齐，要求官方信源 | 当前主流对齐模型 |

## 安装与使用

```bash
git clone https://github.com/JunYanXuchina/habsburg-rumor-abm.git
cd habsburg-rumor-abm
pip install -r requirements.txt
cp .env.example .env   # 编辑 .env 填入 DEEPSEEK_API_KEY

# 交互式运行（12 场仿真）
python run_main.py

# 批量运行（120 场仿真）
python formal_run_main.py
```

## 项目结构

```
.
├── run_main.py                   # 交互式实验入口
├── formal_run_main.py            # 批量生产运行入口
├── class/                        # 核心类模块
│   ├── llm_api.py                # LLM API 封装
│   ├── database.py               # 语义向量数据库
│   ├── user_agent.py             # LLM 驱动用户智能体
│   └── simulator.py              # 仿真调度器
├── helper/                       # 工具脚本
│   ├── create_network.py         # ER 随机图生成器
│   └── swap_columns.py           # CSV 列交换工具
├── agents_data/                  # 数据文件
│   ├── agents.json               # 30 个 Agent 人设
│   ├── default_network.json      # 网络拓扑
│   └── health_processed_data.json # 谣言知识库
└── test/                         # 测试脚本
```

## 许可证

MIT License — 详见 [LICENSE](LICENSE)。

## 致谢

本项目参考并受益于：

- [Hudayday/rumors-in-multi-agent](https://github.com/Hudayday/rumors-in-multi-agent) — WMAC 2025 (AAAI 2025 Workshop) 论文：基于 LLM Agent 的社交网络谣言传播仿真，及其底层的 [MIT-REALM](https://yongchao98.github.io/MIT-REALM-Multi-Robot/) 多智能体仿真框架
