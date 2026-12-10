<div align="center">

# 供应链韧性 × AI 与大数据：50 篇核心文献系统综述与证据矩阵（2018–2026）

**Supply Chain Resilience + AI & Big Data: A Closed-Set Systematic Literature Review & Evidence Matrix**

[![Core Papers](https://img.shields.io/badge/Core_Papers-50_%5BS01--S50%5D-1B365D?style=flat-square)](#6-50-篇核心文献快速索引s01s50)
[![Timespan](https://img.shields.io/badge/Timespan-2018--2026-2563EB?style=flat-square)](#3-prisma-文献检索与筛选流程)
[![Data Source](https://img.shields.io/badge/Source-OpenAlex-0891B2?style=flat-square)](#8-数据来源与合规说明)
[![Citation Audit](https://img.shields.io/badge/Out--of--Matrix_Citations-0-16A34A?style=flat-square)](#1-项目概述与证据原则)
[![Toolkit](https://img.shields.io/badge/Python-uv_%7C_openpyxl_%7C_networkx-D97706?style=flat-square)](#7-仓库目录结构与本地复现指南)

[交付物导航](#2-核心交付物导航) · [PRISMA 筛选](#3-prisma-文献检索与筛选流程) · [CiteSpace 图谱](#4-citespace-知识图谱预览) · [进展、空白与延伸议程](#5-核心研究发现与商贸大数据延伸研究议程) · [50 篇索引](#6-50-篇核心文献快速索引s01s50) · [本地复现](#7-仓库目录结构与本地复现指南)

</div>

---

## 1. 项目概述与证据原则

面对公共卫生危机、地缘摩擦与极端气候引发的供应链级联中断，本项目对 **“供应链韧性 + AI / 大数据”** 领域的国际高影响力英文期刊文献开展系统性梳理，产出可复现的 **Excel 证据矩阵、主题综合四栏表 PDF、三页学术综述 PDF/MD 及 CiteSpace 知识图谱套件**，并面向**商贸大数据与智能算法实证研究**提出 4 项基于公开基准数据集的延伸研究问题（RQ1–RQ4）。

> **严格闭环引用声明**：本仓库所有综述论断、四栏综合对比与研究空白分析，均 **100% 严格限定于所筛选的 50 篇核心文献矩阵（`[S01]`–`[S50]`）**，**零表外文献**；所有研究空白均明确标注直接支撑的矩阵文献编号，并可通过 [audit_deliverables.py](scripts/audit_deliverables.py) 自动校验。

---

## 2. 核心交付物导航

| 编号 | 交付文件 | 格式与规格 | 核心内容说明 |
| :--- | :--- | :--- | :--- |
| **01** | [50 篇核心文献证据矩阵](outputs/01_%E4%BE%9B%E5%BA%94%E9%93%BE%E9%9F%A7%E6%80%A7AI%E5%A4%A7%E6%95%B0%E6%8D%AE_50%E7%AF%87%E6%A0%B8%E5%BF%83%E6%96%87%E7%8C%AE%E8%AF%81%E6%8D%AE%E7%9F%A9%E9%98%B5.xlsx) | `.xlsx`（3 Sheets） | `50篇核心文献证据矩阵`（16 字段深编 + 可点击 DOI）、`PRISMA筛选与分布统计`（Excel 动态公式）、`主题综合四栏与延伸研究问题` |
| **02** | [主题综合四栏表](outputs/02_%E4%BE%9B%E5%BA%94%E9%93%BE%E9%9F%A7%E6%80%A7AI%E5%A4%A7%E6%95%B0%E6%8D%AE_%E4%B8%BB%E9%A2%98%E7%BB%BC%E5%90%88%E5%9B%9B%E6%A0%8F%E8%A1%A8.pdf) | `.pdf`（A4 横版 3 页） | 四栏结构：`研究子主题 \| 代表文献群 \| 核心研究进展与共识 \| 研究局限与未解空白（每条标注[Sxx]）`，完整覆盖 `[S01]`–`[S50]` |
| **03** | [三页学术文献综述（PDF）](outputs/03_%E4%BE%9B%E5%BA%94%E9%93%BE%E9%9F%A7%E6%80%A7AI%E5%A4%A7%E6%95%B0%E6%8D%AE_%E4%B8%89%E9%A1%B5%E6%96%87%E7%8C%AE%E7%BB%BC%E8%BF%B0.pdf) / [Markdown](outputs/03_%E4%BE%9B%E5%BA%94%E9%93%BE%E9%9F%A7%E6%80%A7AI%E5%A4%A7%E6%95%B0%E6%8D%AE_%E4%B8%89%E9%A1%B5%E6%96%87%E7%8C%AE%E7%BB%BC%E8%BF%B0.md) | `.pdf`（A4 竖版精确 3 页） | 第 1 页 PRISMA 与 T1–T3 进展；第 2 页 T4–T6 进展与五大空白；第 3 页面向商贸大数据与智能算法的 RQ1–RQ4 延伸研究设计 |
| **04** | [CiteSpace 图谱与 WoS 数据目录](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/) | 3×`.png`（300 DPI）+ `.txt` | 关键词共现聚类图、时间线与突现词图、文献耦合演进图，附 [download_50_wos.txt](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/download_50_wos.txt) 与 [导入说明](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/CiteSpace%E5%AF%BC%E5%85%A5%E4%BD%BF%E7%94%A8%E8%AF%B4%E6%98%8E.md) |

---

## 3. PRISMA 文献检索与筛选流程

基于 OpenAlex 学术数据库执行 6 组多维检索式（覆盖 `Big Data / Analytics`、`AI / ML / DL`、`Digital Twin / GNN / RL`、`LLM / Generative AI / Multi-Agent` 等方向），检索与筛选漏斗如下（精确记录见 [`data/prisma_stats.json`](data/prisma_stats.json)）：

| 筛选阶段 | 文献数量 | 保留 / 剔除比例 | 筛选标准与说明 |
| :--- | :---: | :---: | :--- |
| 1. 原始检索命中（`raw_q1`–`raw_q6` 合计） | **300** | 100.0% | 2016–2026 年英文期刊论文 |
| 2. 去除重复文献 | **-28** | -9.3% | 按标准化 DOI 与小写标题去重 |
| 3. 进入题录与摘要初筛 | **272** | 90.7% | 逐条检查元数据完整性与主题相关性 |
| 4. 剔除：元数据或英文摘要缺失 | **-75** | -27.6% | 缺 DOI、缺期刊名或摘要不足 45 词 |
| 5. 剔除：非目标刊物或文献类型 | **-18** | -6.6% | 会议论文集、勘误、非主流/低质刊物 |
| 6. 剔除：偏离核心主题 | **-27** | -9.9% | 非商业/物理供应链韧性（如纯软件供应链、人权映射等） |
| 7. 合格候选池（Eligible Pool） | **152** | 55.9% | 按 `T1`–`T6` 子主题与早/中/近期分层择优 |
| 8. **最终纳入核心证据矩阵** | **50** | 18.4% | 编号 `[S01]`–`[S50]`（2018–2026），全部通读摘要完成 16 字段编码 |

---

## 4. CiteSpace 知识图谱预览

> 可直接使用 [download_50_wos.txt](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/download_50_wos.txt) 导入本地 **CiteSpace 6.x** 复现，操作步骤见 [CiteSpace导入使用说明.md](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/CiteSpace%E5%AF%BC%E5%85%A5%E4%BD%BF%E7%94%A8%E8%AF%B4%E6%98%8E.md)。

<details open>
<summary><strong>图 1：关键词共现与聚类知识图谱（N = 34, E = 169, Density = 0.3012, Q = 0.1398, S = 0.2593）</strong></summary>

![关键词共现与聚类图谱](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/Fig1_%E5%85%B3%E9%94%AE%E8%AF%8D%E5%85%B1%E7%8E%B0%E4%B8%8E%E8%81%9A%E7%B1%BB%E5%9B%BE%E8%B0%B1.png)

</details>

<details open>
<summary><strong>图 2：研究演进时间线与 Top 12 热点突现关键词图谱（2018–2026）</strong></summary>

![研究演进时间线与热点突现图](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/Fig2_%E7%A0%94%E7%A9%B6%E6%BC%94%E8%BF%9B%E6%97%B6%E9%97%B4%E7%BA%BF%E4%B8%8E%E7%83%AD%E7%82%B9%E7%AA%81%E7%8E%B0%E5%9B%BE.png)

</details>

<details open>
<summary><strong>图 3：50 篇核心文献共被引耦合网络与年度技术范式迁移图</strong></summary>

![文献共被引与发文演进图](outputs/04_CiteSpace%E5%9B%BE%E8%B0%B1/Fig3_%E6%96%87%E7%8C%AE%E5%85%B1%E8%A2%AB%E5%BC%95%E4%B8%8E%E5%8F%91%E6%96%87%E6%BC%94%E8%BF%9B%E5%9B%BE.png)

</details>

---

## 5. 核心研究发现与商贸大数据延伸研究议程

### 5.1 六大研究子主题与文献分布（核心研究进展）

| 子主题 | 研究焦点 | 纳入篇数 | 篇均被引 | 代表文献群（全覆盖 `[S01]`–`[S50]`） |
| :--- | :--- | :---: | :---: | :--- |
| **T1** | 大数据与AI能力驱动供应链韧性的理论与实证机制 | 10 篇 | 415.5 | `[S03]`, `[S04]`, `[S07]`, `[S09]`, `[S11]`, `[S12]`, `[S17]`, `[S29]`, `[S40]`, `[S42]` |
| **T2** | 机器学习/深度学习与可解释AI（XAI）中断预测与风险评估 | 10 篇 | 194.8 | `[S08]`, `[S18]`, `[S19]`, `[S22]`, `[S23]`, `[S24]`, `[S25]`, `[S26]`, `[S27]`, `[S36]` |
| **T3** | 图神经网络（GNN）与贝叶斯网络级联风险/涟漪效应建模 | 8 篇 | 463.0 | `[S01]`, `[S06]`, `[S10]`, `[S13]`, `[S16]`, `[S30]`, `[S31]`, `[S37]` |
| **T4** | 数字孪生（Digital Twin）与混合仿真优化赋能韧性恢复 | 8 篇 | 421.2 | `[S05]`, `[S14]`, `[S15]`, `[S20]`, `[S28]`, `[S39]`, `[S43]`, `[S45]` |
| **T5** | 强化学习（RL/MARL）与多智能体动态决策抗扰动 | 7 篇 | 35.9 | `[S02]`, `[S21]`, `[S32]`, `[S33]`, `[S35]`, `[S38]`, `[S48]` |
| **T6** | 生成式AI与大语言模型（LLM）驱动的新一代风险识别与协同 | 7 篇 | 20.1 | `[S34]`, `[S41]`, `[S44]`, `[S46]`, `[S47]`, `[S49]`, `[S50]` |

### 5.2 五大跨文献系统性空白（研究局限与未解缺口）

1. **G1 · 主被动韧性分化与“预测—处方”闭环断层** `[S18, S19, S26, S27, S28, S40]`：实证表明大数据分析对事后被动恢复显著而对事前主动预防不显著 [S40]；同时技术研究多停留在单纯风险预测或异常检测 [S19, S26, S27, S28]，预测信号未能自动转化为可执行采购/库存处方，主动与被动组态路径亦存在差异 [S18]。
2. **G2 · 静态图快照与高频非结构化文本信号的割裂** `[S06, S10, S13, S30, S31, S34, S49]`：现有 GNN 与贝叶斯网络研究多基于静态供应链拓扑或低频年度数据 [S06, S10, S13, S30, S31]，而 LLM 新闻风险抽取 [S34, S49] 尚未自动接入图节点/连边权重实时更新，难以应对动态级联传播。
3. **G3 · LLM 风险识别评测局限与“幻觉→优化 solver”敏感性未知** `[S41, S44, S46, S47, S50]`：现有 LLM 评测受限于小样本一级供应商英文新闻（120 篇）或二分类单一模型设定 [S46, S50]，也缺少多语种检验 [S47]；更关键的是，当 LLM 抽取的文本信号接入 MIP 等硬约束优化器时 [S44]，幻觉误差对最优解可行性的冲击及能耗/安全代价 [S41] 仍缺乏定量评估。
4. **G4 · 多智能体/数字孪生脱离真实业务基准与异质约束** `[S02, S05, S14, S15, S20, S21, S35, S38, S43, S45, S48]`：数字孪生与 RL/MARL 大量依赖合成算例或单一案例，跨企业实时 ERP/金融数据流尚未打通 [S05, S14, S15, S20, S43, S45]，且物理微分约束模型 [S38] 与商业多级网络 [S21, S35, S48] 间缺乏统一开源基准。
5. **G5 · 可解释性（XAI）仅止于事后归因，缺乏跨企业数据共享落地激励** `[S03, S07, S11, S12, S17, S25, S29, S42]`：实证调查多采用单一国家主观问卷 [S03, S12, S17, S29] 或年报双边指标 [S42]；技术侧的 XAI 仍偏重事后特征归因 [S25]，如何在双边依赖不对称下实现隐私安全的数据共享与可信解释尚待突破 [S07, S11, S42]。

### 5.3 基于商贸大数据与智能算法的延伸研究问题（RQ1–RQ4）

| 编号 | 延伸研究问题与方向 | 对应空白及支撑文献 | 公开数据集 | 推荐技术框架 |
| :--- | :--- | :--- | :--- | :--- |
| **RQ1** | 面向商贸履约延迟与缺货预警的可解释机器学习（LightGBM + SHAP）基准研究 | G1 / G5 `[S19, S25, S26, S27, S40]` | DataCo Global Supply Chain 公开商贸供应链数据集（约 18 万条跨区域订单、物流方式与履约状态记录） | `Python + Pandas + Scikit-learn + LightGBM / XGBoost + SHAP` |
| **RQ2** | 融合节点属性与图注意力机制（GCN/GAT）的供应网络断供传导与隐性连边预测 | G2 `[S10, S13, S30, S31]` | SupplyGraph 公开供应链基准图数据集（含工厂/仓库/分销商多级拓扑与时序销量）或上市公司公开供需关系网络 | `Python + NetworkX + PyTorch Geometric（GCN / GAT）+ Matplotlib` |
| **RQ3** | 面向跨境商贸多语种新闻流的大语言模型（LLM）风险诱因分类与幻觉抑制评测 | G3 `[S34, S44, S46, S50]` | 自建 150–200 条中英文港口、关税及极端天气新闻标注语料（源自 GDELT 与公开财经信息流，双人交叉标注 4 类风险等级） | `Python + 商用/开源 LLM API + Pydantic（JSON Schema 校验）+ Scikit-learn` |
| **RQ4** | 面向多级分销中断场景的强化学习（PPO）动态补货与库存缓冲位点仿真研究 | G4 `[S02, S14, S20, S32, S45, S48]` | 基于 SimPy 与 Gymnasium 构建的参数化“供应商—分销中心—零售商”多周期随机中断离散事件仿真环境 | `Python + SimPy + Gymnasium + Stable-Baselines3（PPO）+ Matplotlib` |

**分阶段研究推进规划（阶梯式实证路径）**：
1. **阶段一 · 基准建模与可解释/语义评测（`RQ1` 与 `RQ3`）**：依托公开商贸订单建立 `LightGBM + SHAP` 履约预警基准（`RQ1`），或构建 150–200 条多语种商贸新闻语料开展 `Temperature` 消融与 JSON Schema 幻觉抑制评测（`RQ3`）。
2. **阶段二 · 网络拓扑与风险传导建模（`RQ2`）**：基于 `NetworkX + PyTorch Geometric` 在 `SupplyGraph` 上对比“无图 MLP vs GCN vs GAT”及异构属性对断供传导预测的边际增益。
3. **阶段三 · 动态仿真与序贯决策优化（`RQ4`）**：依托 `SimPy + Gymnasium + Stable-Baselines3 (PPO)` 构建随机中断仿真环境，量化比较强化学习与经典 `(s, S)` 策略的帕累托边界及上下游缓冲位点敏感性。

---

## 6. 50 篇核心文献快速索引（`[S01]`–`[S50]`）

<details>
<summary>点击展开完整 50 篇核心文献索引表（按发表年份升序、被引降序排列，含全部 DOI）</summary>

| 编号 | 年份 | 规范简称 | 论文标题 | 来源期刊 | 主题 | 被引 | DOI |
| :---: | :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| `[S01]` | 2018 | Ivanov et al. (2018) | The impact of digital technology and Industry 4.0 on the ripple effect and supply chain risk analytics | *International Journal of Production Research* | `T3` | 2,847 | [10.1080/00207543.2018.1488086](https://doi.org/10.1080/00207543.2018.1488086) |
| `[S02]` | 2018 | Aghaie et al. (2018) | Simulation based optimization of a stochastic supply chain considering supplier disruption: An agent-based modeling and reinforcement learning | *Scientia Iranica* | `T5` | 24 | [10.24200/sci.2018.20789](https://doi.org/10.24200/sci.2018.20789) |
| `[S03]` | 2019 | Dubey et al. (2019) | Empirical investigation of data analytics capability and organizational flexibility as complements to supply chain resilience | *International Journal of Production Research* | `T1` | 1,213 | [10.1080/00207543.2019.1582820](https://doi.org/10.1080/00207543.2019.1582820) |
| `[S04]` | 2019 | Singh et al. (2019) | Building supply chain risk resilience: Role of big data analytics in supply chain disruption mitigation | *Benchmarking An International Journal* | `T1` | 267 | [10.1108/bij-10-2018-0346](https://doi.org/10.1108/bij-10-2018-0346) |
| `[S05]` | 2020 | Ivanov et al. (2020) | A digital supply chain twin for managing the disruption risks and resilience in the era of Industry 4.0 | *Production Planning & Control* | `T4` | 2,823 | [10.1080/09537287.2020.1768450](https://doi.org/10.1080/09537287.2020.1768450) |
| `[S06]` | 2020 | Liu et al. (2020) | A new robust dynamic Bayesian network approach for disruption risk assessment under the supply chain ripple effect | *International Journal of Production Research* | `T3` | 99 | [10.1080/00207543.2020.1841318](https://doi.org/10.1080/00207543.2020.1841318) |
| `[S07]` | 2021 | Modgil et al. (2021) | Artificial intelligence for supply chain resilience: learning from Covid-19 | *The International Journal of Logistics Management* | `T1` | 876 | [10.1108/ijlm-02-2021-0094](https://doi.org/10.1108/ijlm-02-2021-0094) |
| `[S08]` | 2021 | Belhadi et al. (2021) | Building supply-chain resilience: an artificial intelligence-based technique and decision-making framework | *International Journal of Production Research* | `T2` | 539 | [10.1080/00207543.2021.1950935](https://doi.org/10.1080/00207543.2021.1950935) |
| `[S09]` | 2021 | Modgil et al. (2021) | AI technologies and their impact on supply chain resilience during COVID-19 | *International Journal of Physical Distribution & Logistics Management* | `T1` | 402 | [10.1108/ijpdlm-12-2020-0434](https://doi.org/10.1108/ijpdlm-12-2020-0434) |
| `[S10]` | 2021 | Kosasih et al. (2021) | A machine learning approach for predicting hidden links in supply chain with graph neural networks | *International Journal of Production Research* | `T3` | 302 | [10.1080/00207543.2021.1956697](https://doi.org/10.1080/00207543.2021.1956697) |
| `[S11]` | 2021 | Bechtsis et al. (2021) | Data-driven secure, resilient and sustainable supply chains: gaps, opportunities, and a new generalised data sharing and data monetisation framework | *International Journal of Production Research* | `T1` | 282 | [10.1080/00207543.2021.1957506](https://doi.org/10.1080/00207543.2021.1957506) |
| `[S12]` | 2022 | Dubey et al. (2022) | Impact of artificial intelligence-driven big data analytics culture on agility and resilience in humanitarian supply chain: A practice-based view | *International Journal of Production Economics* | `T1` | 461 | [10.1016/j.ijpe.2022.108618](https://doi.org/10.1016/j.ijpe.2022.108618) |
| `[S13]` | 2022 | Kosasih et al. (2022) | Towards knowledge graph reasoning for supply chain risk management using graph neural networks | *International Journal of Production Research* | `T3` | 245 | [10.1080/00207543.2022.2100841](https://doi.org/10.1080/00207543.2022.2100841) |
| `[S14]` | 2022 | Badakhshan et al. (2022) | Applying digital twins for inventory and cash management in supply chains under physical and financial disruptions | *International Journal of Production Research* | `T4` | 187 | [10.1080/00207543.2022.2093682](https://doi.org/10.1080/00207543.2022.2093682) |
| `[S15]` | 2022 | Lv et al. (2022) | Digital Twins on the Resilience of Supply Chain Under COVID-19 Pandemic | *IEEE Transactions on Engineering Management* | `T4` | 94 | [10.1109/tem.2022.3195903](https://doi.org/10.1109/tem.2022.3195903) |
| `[S16]` | 2022 | Sindhwani et al. (2022) | Ripple effect mitigation capabilities of a hub and spoke distribution network: an empirical analysis of pharmaceutical supply chains in India | *International Journal of Production Research* | `T3` | 47 | [10.1080/00207543.2022.2098073](https://doi.org/10.1080/00207543.2022.2098073) |
| `[S17]` | 2023 | Dey et al. (2023) | Artificial intelligence-driven supply chain resilience in Vietnamese manufacturing small- and medium-sized enterprises | *International Journal of Production Research* | `T1` | 498 | [10.1080/00207543.2023.2179859](https://doi.org/10.1080/00207543.2023.2179859) |
| `[S18]` | 2023 | Jiang et al. (2023) | Antecedent configurations toward supply chain resilience: The joint impact of supply chain integration and big data analytics capability | *Journal of Operations Management* | `T2` | 315 | [10.1002/joom.1282](https://doi.org/10.1002/joom.1282) |
| `[S19]` | 2023 | Jauhar et al. (2023) | How to use no-code artificial intelligence to predict and minimize the inventory distortions for resilient supply chains | *International Journal of Production Research* | `T2` | 153 | [10.1080/00207543.2023.2166139](https://doi.org/10.1080/00207543.2023.2166139) |
| `[S20]` | 2023 | Badakhshan et al. (2023) | Deploying hybrid modelling to support the development of a digital twin for supply chain master planning under disruptions | *International Journal of Production Research* | `T4` | 79 | [10.1080/00207543.2023.2244604](https://doi.org/10.1080/00207543.2023.2244604) |
| `[S21]` | 2023 | Kim et al. (2023) | A multi-agent reinforcement learning model for inventory transshipments under supply chain disruption | *IISE Transactions* | `T5` | 65 | [10.1080/24725854.2023.2217248](https://doi.org/10.1080/24725854.2023.2217248) |
| `[S22]` | 2023 | Li et al. (2023) | Developing capabilities for supply chain resilience in a post-COVID world: A machine learning-based thematic analysis | *IISE Transactions* | `T2` | 46 | [10.1080/24725854.2023.2176951](https://doi.org/10.1080/24725854.2023.2176951) |
| `[S23]` | 2023 | Kumar et al. (2023) | Digging DEEP: Futuristic building blocks of omni-channel healthcare supply chains resiliency using machine learning approach | *Journal of Business Research* | `T2` | 33 | [10.1016/j.jbusres.2023.113903](https://doi.org/10.1016/j.jbusres.2023.113903) |
| `[S24]` | 2024 | Riad et al. (2024) | Enhancing Supply Chain Resilience Through Artificial Intelligence: Developing a Comprehensive Conceptual Framework for AI Implementation and Supply Chain Optimization | *Logistics* | `T2` | 312 | [10.3390/logistics8040111](https://doi.org/10.3390/logistics8040111) |
| `[S25]` | 2024 | R. et al. (2024) | Explainable artificial intelligence and agile decision-making in supply chain cyber resilience | *Decision Support Systems* | `T2` | 259 | [10.1016/j.dss.2024.114194](https://doi.org/10.1016/j.dss.2024.114194) |
| `[S26]` | 2024 | Li et al. (2024) | End-to-end supply chain resilience management using deep learning, survival analysis, and explainable artificial intelligence | *International Journal of Production Research* | `T2` | 120 | [10.1080/00207543.2024.2367685](https://doi.org/10.1080/00207543.2024.2367685) |
| `[S27]` | 2024 | Jauhar et al. (2024) | Explainable artificial intelligence to improve the resilience of perishable product supply chains by leveraging customer characteristics | *Annals of Operations Research* | `T2` | 81 | [10.1007/s10479-024-06348-z](https://doi.org/10.1007/s10479-024-06348-z) |
| `[S28]` | 2024 | Ashraf et al. (2024) | Disruption detection for a cognitive digital supply chain twin using hybrid deep learning | *Operational Research* | `T4` | 79 | [10.1007/s12351-024-00831-y](https://doi.org/10.1007/s12351-024-00831-y) |
| `[S29]` | 2024 | Dai et al. (2024) | Unveiling the impact of the congruence between artificial intelligence and explorative learning on supply chain resilience | *International Journal of Operations & Production Management* | `T1` | 58 | [10.1108/ijopm-12-2023-0990](https://doi.org/10.1108/ijopm-12-2023-0990) |
| `[S30]` | 2024 | Tu et al. (2024) | Using graph neural network to conduct supplier recommendation based on large-scale supply chain | *International Journal of Production Research* | `T3` | 49 | [10.1080/00207543.2024.2344661](https://doi.org/10.1080/00207543.2024.2344661) |
| `[S31]` | 2024 | Yang et al. (2024) | Post-hazard supply chain disruption: Predicting firm-level sales using graph neural network | *International Journal of Disaster Risk Reduction* | `T3` | 44 | [10.1016/j.ijdrr.2024.104664](https://doi.org/10.1016/j.ijdrr.2024.104664) |
| `[S32]` | 2024 | Bussieweke et al. (2024) | Optimisation of recovery policies in the era of supply chain disruptions: a system dynamics and reinforcement learning approach | *International Journal of Production Research* | `T5` | 31 | [10.1080/00207543.2024.2383293](https://doi.org/10.1080/00207543.2024.2383293) |
| `[S33]` | 2024 | Aboutorab et al. (2024) | Adaptive identification of supply chain disruptions through reinforcement learning | *Expert Systems with Applications* | `T5` | 30 | [10.1016/j.eswa.2024.123477](https://doi.org/10.1016/j.eswa.2024.123477) |
| `[S34]` | 2024 | Shahsavari et al. (2024) | Event Identification for Supply Chain Risk Management Through News Analysis by Using Large Language Models | *The Review of Socionetwork Strategies* | `T6` | 30 | [10.1007/s12626-024-00169-z](https://doi.org/10.1007/s12626-024-00169-z) |
| `[S35]` | 2024 | Bi et al. (2024) | Heterogeneous Risk Management Using a Multi-Agent Framework for Supply Chain Disruption Response | *IEEE Robotics and Automation Letters* | `T5` | 12 | [10.1109/lra.2024.3388838](https://doi.org/10.1109/lra.2024.3388838) |
| `[S36]` | 2025 | Balan et al. (2025) | Machine learning and artificial intelligence methods and applications for post-crisis supply chain resiliency and recovery | *Supply Chain Analytics* | `T2` | 90 | [10.1016/j.sca.2025.100121](https://doi.org/10.1016/j.sca.2025.100121) |
| `[S37]` | 2025 | Kotecha et al. (2025) | Leveraging graph neural networks and multi-agent reinforcement learning for inventory control in supply chains | *Computers & Chemical Engineering* | `T3` | 71 | [10.1016/j.compchemeng.2025.109111](https://doi.org/10.1016/j.compchemeng.2025.109111) |
| `[S38]` | 2025 | Liu et al. (2025) | Coordinated Physics-Informed Multi-Agent Reinforcement Learning for Risk-Aware Supply Chain Optimization | *IEEE Access* | `T5` | 70 | [10.1109/access.2025.3629716](https://doi.org/10.1109/access.2025.3629716) |
| `[S39]` | 2025 | Singh (2025) | Transforming humanitarian supply chains with digital twin technology: a study on resilience and agility | *The International Journal of Logistics Management* | `T4` | 54 | [10.1108/ijlm-08-2024-0504](https://doi.org/10.1108/ijlm-08-2024-0504) |
| `[S40]` | 2025 | Jiang et al. (2025) | How big data analytics capabilities drive supply chain resilience: the mediating roles of supply chain visibility and flexibility | *International Journal of Physical Distribution & Logistics Management* | `T1` | 53 | [10.1108/ijpdlm-07-2024-0252](https://doi.org/10.1108/ijpdlm-07-2024-0252) |
| `[S41]` | 2025 | Yoon et al. (2025) | Risk Management and Macroeconomic Disruptions in Supply Chains: The Role of Blockchain, Digital Twins, Generative AI, and Quantum Computing | *IEEE Transactions on Engineering Management* | `T6` | 46 | [10.1109/tem.2025.3585433](https://doi.org/10.1109/tem.2025.3585433) |
| `[S42]` | 2025 | Lu et al. (2025) | Whose AI matters? Examining the bilateral effects of AI capability orientation on supply chain resilience | *International Journal of Operations & Production Management* | `T1` | 45 | [10.1108/ijopm-09-2024-0790](https://doi.org/10.1108/ijopm-09-2024-0790) |
| `[S43]` | 2025 | Badakhshan et al. (2025) | Integrating digital twin and blockchain for responsive working capital management in supply chains facing financial disruptions | *International Journal of Production Research* | `T4` | 38 | [10.1080/00207543.2025.2507112](https://doi.org/10.1080/00207543.2025.2507112) |
| `[S44]` | 2025 | Lin et al. (2025) | Generative AI-Driven resilience in supply chain management: UNISONE framework for disruption modelling and capacity optimisation | *International Journal of Production Research* | `T6` | 24 | [10.1080/00207543.2025.2574412](https://doi.org/10.1080/00207543.2025.2574412) |
| `[S45]` | 2025 | Malekzadeh et al. (2025) | A supply chain digital twin for resilience analysis under immediate and long-term disruptions: a case study in plastic parts’ manufacturing | *International Journal of Production Research* | `T4` | 16 | [10.1080/00207543.2025.2551243](https://doi.org/10.1080/00207543.2025.2551243) |
| `[S46]` | 2025 | Zhao et al. (2025) | Benchmarking large language models for supply chain risk identification: an extended evaluation within the LARD-SC framework | *Service Oriented Computing and Applications* | `T6` | 11 | [10.1007/s11761-025-00474-7](https://doi.org/10.1007/s11761-025-00474-7) |
| `[S47]` | 2025 | Guo et al. (2025) | Measuring climate risk with ChatGPT: the influence of firms market value within supply chains in China | *International Journal of Logistics Research and Applications* | `T6` | 10 | [10.1080/13675567.2025.2480630](https://doi.org/10.1080/13675567.2025.2480630) |
| `[S48]` | 2026 | Bian et al. (2026) | Assessing Green Public Supply Chains Resilience Under Carbon Neutrality Goals: A Multi-Agent Reinforcement Learning Framework | *IEEE Access* | `T5` | 19 | [10.1109/access.2026.3720389](https://doi.org/10.1109/access.2026.3720389) |
| `[S49]` | 2026 | Quan et al. (2026) | Leveraging large language models to enhance multi-agent risk assessment in supply chain networks | *International Journal of Production Research* | `T6` | 17 | [10.1080/00207543.2026.2619562](https://doi.org/10.1080/00207543.2026.2619562) |
| `[S50]` | 2026 | Kühl et al. (2026) | Leveraging AI for accurate supply chain risk classification: optimizing the operational parameter space of LLMs | *The International Journal of Logistics Management* | `T6` | 3 | [10.1108/ijlm-02-2025-0124](https://doi.org/10.1108/ijlm-02-2025-0124) |

</details>

---

## 7. 仓库目录结构与本地复现指南

```text
sc-resilience-ai-review/
├── .gitignore                                   # 忽略 tmp/、__pycache__/ 与系统临时文件
├── README.md                                    # 项目文档与全量索引（本文件）
├── .licenses/
│   └── literature_search_openalex_LICENSE.txt   # OpenAlex 服务条款核对与检索时间戳记录
├── data/
│   ├── raw_q1.json ~ raw_q6.json                # OpenAlex 6 组原始检索返回（共 300 条，全量留存）
│   ├── prisma_stats.json                        # PRISMA 去重与分层筛选统计 JSON
│   ├── papers_50_raw.json                       # 50 篇核心文献原始元数据与重构摘要
│   ├── papers_50_abstracts.txt                  # 50 篇核验英文摘要文本
│   ├── papers_50_coded.json                     # 50 篇 16 字段深度编码数据集
│   ├── cited_refs_meta.json                     # Top 40 高频共被引参考文献元数据
│   └── top40_ref_ids.txt                        # Top 40 共被引 OpenAlex ID 列表
├── scripts/
│   ├── screen_papers.py                         # PRISMA 去重与分层筛选脚本
│   ├── generate_coded_json.py                   # 50 篇结构化证据编码生成脚本
│   ├── synthesis_data.py                        # 四栏综合表、五大空白与 RQ1–RQ4 规范数据源
│   ├── build_excel.py                           # 生成 3-Sheet Excel 证据矩阵
│   ├── build_citespace.py                       # 导出 WoS 文件并生成 3 张 300 DPI 知识图谱
│   ├── build_pdfs.py                            # 基于 Edge Headless 渲染四栏表 PDF 与三页综述 PDF
│   ├── audit_deliverables.py                    # 闭环引用零表外文献与页数/格式审计脚本
│   └── upload_to_github.py                      # GitHub REST API 自动建仓与全量同步脚本
└── outputs/
    ├── 01_供应链韧性AI大数据_50篇核心文献证据矩阵.xlsx
    ├── 02_供应链韧性AI大数据_主题综合四栏表.pdf
    ├── 03_供应链韧性AI大数据_三页文献综述.pdf
    ├── 03_供应链韧性AI大数据_三页文献综述.md
    └── 04_CiteSpace图谱/
        ├── Fig1_关键词共现与聚类图谱.png
        ├── Fig2_研究演进时间线与热点突现图.png
        ├── Fig3_文献共被引与发文演进图.png
        ├── download_50_wos.txt
        └── CiteSpace导入使用说明.md
```

### 本地复现与完整性审计

本项目全部脚本均采用相对路径（`Path(__file__).resolve().parent.parent`），可在任意目录下通过 [`uv`](https://docs.astral.sh/uv/) 一键复现：

```powershell
# 1. 重新筛选与编码（基于本地 raw_q1~q6.json，无需联网）
python scripts/screen_papers.py
python scripts/generate_coded_json.py

# 2. 重新生成 Excel 矩阵、CiteSpace 图谱及 PDF 文档
uv run --with openpyxl python scripts/build_excel.py
uv run --with matplotlib --with networkx --with scipy --with numpy python scripts/build_citespace.py
uv run --with pypdf python scripts/build_pdfs.py

# 3. 执行闭环引用与全量交付物审计（应输出 ALL CHECKS PASSED）
uv run --with openpyxl --with pypdf python scripts/audit_deliverables.py
```

---

## 8. 数据来源与合规说明

- **文献元数据源**：本项目题录、摘要索引与引文网络数据检索自 **OpenAlex**（[https://help.openalex.org/](https://help.openalex.org/)），相关接口查询记录与时间戳留存于 [`.licenses/literature_search_openalex_LICENSE.txt`](.licenses/literature_search_openalex_LICENSE.txt)。
- **版权与许可提示**：本仓库提供文献元数据、结构化编码摘要及分析脚本以供学术研究与教学参考；如需获取或分发各篇原文 PDF，请遵守 OpenAlex 服务条款及相应期刊出版商的版权与开放获取许可协议。
