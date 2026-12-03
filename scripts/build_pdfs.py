import html
import json
import pathlib
import subprocess
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUT = BASE / "outputs"
TMP = BASE / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(BASE / "scripts"))
from synthesis_data import SYNTHESIS_ROWS, CROSS_GAPS, FRESHMAN_RQS

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def render_pdf(html_path: pathlib.Path, pdf_path: pathlib.Path):
    cmd = [
        EDGE_PATH,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    if not pdf_path.exists():
        raise RuntimeError(f"PDF not created: {pdf_path}\n{res.stderr}")


def build_four_column_pdf(papers: list[dict]):
    p_map = {p["id"]: p for p in papers}

    rows_html = []
    for sr in SYNTHESIS_ROWS:
        rep_items = []
        for sid in sr["paper_ids"]:
            p = p_map[sid]
            rep_items.append(
                f"<div class='rep-item'><span class='sid'>[{sid}]</span> "
                f"{html.escape(p['citation_short'])} — <em>{html.escape(p['journal'])}</em></div>"
            )
        rep_html = "\n".join(rep_items)

        prog_lines = [
            f"<p>{html.escape(line)}</p>"
            for line in sr["progress"].split("\n")
            if line.strip()
        ]
        prog_html = "\n".join(prog_lines)

        gaps_html = "<ol class='gap-list'>" + "".join(
            f"<li>{html.escape(g)}</li>" for g in sr["gaps"]
        ) + "</ol>"

        rows_html.append(
            f"""
            <tr>
              <td class="col-theme">
                <div class="theme-badge">{html.escape(sr['theme_id'])}</div>
                <div class="theme-title">{html.escape(sr['theme_label'].split('：', 1)[-1])}</div>
                <div class="theme-cnt">共 {len(sr['paper_ids'])} 篇</div>
              </td>
              <td class="col-rep">{rep_html}</td>
              <td class="col-prog">{prog_html}</td>
              <td class="col-gap">{gaps_html}</td>
            </tr>
            """
        )

    doc_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>供应链韧性 + AI/大数据 50篇核心文献主题综合四栏表</title>
<style>
  @page {{
    size: A4 landscape;
    margin: 10mm 11mm;
  }}
  body {{
    font-family: "Microsoft YaHei", "PingFang SC", "SimSun", sans-serif;
    color: #1E293B;
    font-size: 8.6pt;
    line-height: 1.42;
    margin: 0;
  }}
  .header-banner {{
    border-bottom: 2px solid #1B365D;
    padding-bottom: 5px;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}
  .header-banner h1 {{
    font-size: 13.5pt;
    color: #1B365D;
    margin: 0;
  }}
  .header-meta {{
    font-size: 8pt;
    color: #475569;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
  }}
  thead {{
    display: table-header-group;
  }}
  th {{
    background-color: #1B365D;
    color: #FFFFFF;
    font-weight: bold;
    text-align: center;
    padding: 6px 6px;
    border: 1px solid #1B365D;
    font-size: 9pt;
  }}
  td {{
    border: 1px solid #CBD5E1;
    padding: 6px 7px;
    vertical-align: top;
    word-wrap: break-word;
  }}
  tr {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  tbody tr:nth-child(even) {{
    background-color: #F8FAFC;
  }}
  .col-theme {{ width: 13%; text-align: left; }}
  .col-rep {{ width: 24%; }}
  .col-prog {{ width: 33%; }}
  .col-gap {{ width: 30%; }}
  .theme-badge {{
    display: inline-block;
    background: #1B365D;
    color: #fff;
    font-weight: bold;
    font-size: 8.5pt;
    padding: 1px 6px;
    border-radius: 3px;
    margin-bottom: 4px;
  }}
  .theme-title {{
    font-weight: bold;
    color: #0F172A;
    font-size: 8.8pt;
    margin-bottom: 4px;
  }}
  .theme-cnt {{
    font-size: 7.8pt;
    color: #475569;
  }}
  .rep-item {{
    margin-bottom: 2.5px;
    font-size: 7.9pt;
    line-height: 1.32;
  }}
  .sid {{
    font-weight: bold;
    color: #1D4ED8;
  }}
  .col-prog p {{
    margin: 0 0 4px 0;
    text-align: justify;
  }}
  .gap-list {{
    margin: 0;
    padding-left: 14px;
  }}
  .gap-list li {{
    margin-bottom: 4px;
    text-align: justify;
  }}
  .footer-note {{
    margin-top: 7px;
    font-size: 7.6pt;
    color: #475569;
    border-top: 1px solid #CBD5E1;
    padding-top: 4px;
  }}
</style>
</head>
<body>
  <div class="header-banner">
    <div>
      <h1>供应链韧性 + AI / 大数据研究主题综合四栏表（基于 50 篇核心文献证据矩阵）</h1>
    </div>
    <div class="header-meta">
      严格闭环引用：[S01]–[S50]（2018–2026 SCI/SSCI 核心期刊）| 零表外文献
    </div>
  </div>

  <table>
    <thead>
      <tr>
        <th style="width:13%;">研究子主题</th>
        <th style="width:24%;">代表文献群（覆盖全部 50 篇）</th>
        <th style="width:33%;">当前已有进展（大家在做什么）</th>
        <th style="width:30%;">未完成之处与空白（每条均标注支撑文献）</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>

  <div class="footer-note">
    <strong>证据溯源声明：</strong>本表所有编号 [S01]–[S50] 严格对应《01_供应链韧性AI大数据_50篇核心文献证据矩阵.xlsx》中的 50 篇入选文献，未引入任何表外文献；第四栏每条空白均明确标注直接支撑的矩阵文献编号。
  </div>
</body>
</html>"""

    html_path = TMP / "four_col_table.html"
    pdf_path = OUT / "02_供应链韧性AI大数据_主题综合四栏表.pdf"
    html_path.write_text(doc_html, encoding="utf-8")
    render_pdf(html_path, pdf_path)
    return html_path, pdf_path


def build_three_page_review(papers: list[dict], prisma: dict):
    # Canonical Markdown version (for auditing & easy reading)
    md_text = f"""# 人工智能与大数据赋能供应链韧性：研究进展、核心空白与商贸大数据本科切入点（2016–2026）

**摘要**：面对地缘冲突、极端气候与公共卫生危机引发的供应链级联中断，如何借助大数据与人工智能（AI）增强供应链韧性已成为全球运营与商贸管理的核心议题。本文严格依据 OpenAlex 数据库 PRISMA 筛选规范，对初筛得到的 {prisma['records_screened']} 篇英文期刊文献进行多维过滤与分层遴选，最终纳入 2018–2026 年高影响力核心期刊文献 **50 篇（编号 `[S01]`–`[S50]`）**构建闭环证据矩阵。系统综述表明，当前学界沿 **T1（大数据/AI实证机制，10篇）→ T2（ML/DL/XAI 预测评估，10篇）→ T3（GNN/贝叶斯级联传播，8篇）→ T4（数字孪生仿真恢复，8篇）→ T5（RL/MARL 动态抗扰动，7篇）→ T6（生成式 AI 与 LLM 协同，7篇）** 六大路径演进；然而在“主被动韧性分化与预测—处方闭环”“静态图与高频非结构化文本融合”“LLM 幻觉对硬约束优化器的冲击”及“商业多级真实基准”等方面仍存在五大显著空白（`[S01]`–`[S50]` 实证支撑）。据此，本文进一步为**大一商贸大数据专业（偏 AI/算法落地）**提炼出 4 个可直接开展的最小可行（MVP）小研究问题（RQ1–RQ4）。

**关键词**：供应链韧性；大数据分析；图神经网络；数字孪生；强化学习；大语言模型

---

## 1. 引言与 PRISMA 文献筛选方法

全球供应链在经历公共卫生危机、贸易摩擦与自然灾害等高频冲击后，传统依赖静态安全库存与经验判断的风险管理范式已难以应对长周期“涟漪效应”（Ripple Effect）`[S01, S05, S32]`。围绕“大数据与 AI 如何增强供应链韧性”，本研究在 OpenAlex 检索 2016–2026 年英文期刊文献，经 6 组复合检索式共命中 **{prisma['raw_total']} 篇**原始记录；基于 DOI 与标题去重剔除 {prisma['duplicates_removed']} 篇后，对 **{prisma['records_screened']} 篇**题录开展规范性筛选：剔除元数据或英文摘要缺失（<45 词）{prisma['excluded_missing_metadata_or_abstract']} 篇、非目标刊物或会议勘误 {prisma['excluded_non_target_venue_or_type']} 篇、偏离核心主题 {prisma['excluded_off_topic']} 篇，形成 **{prisma['eligible_pool']} 篇**合格候选池；再按六大技术子主题与早/中/近期分层择优，最终锁定 **50 篇高影响力期刊文献（`[S01]`–`[S50]`）**（其中 *IJPR* 15 篇、*IJOPM/IJLM/IJPDLM/IJPE/JOM/DSS/IISE Trans/IEEE TEM* 等国际权威期刊占绝大多数，跨越 2018–2026 年完整演进周期）。本文后续全部论断与空白分析均严格以该 50 篇证据矩阵为闭环依据，**不引入任何表外文献**。

## 2. 当前研究热点与进展：“大家都在做什么”

### 2.1 大数据/AI 能力实证机制（T1，10 篇）与 ML/DL/XAI 风险预测（T2，10 篇）
早期及实证主线聚焦“技术资源如何转化为组织级韧性”。基于组织信息处理理论（OIPT）、资源基础观（RBV）、实践基础观（PBV）与动态能力理论，研究证实大数据分析能力（DAC/BDA）可通过提升供应链可视性、柔性、即兴能力与预判能力显著增强韧性 `[S03, S04, S12, S17, S40]`；同时揭示单纯依赖过往中断经验反而抑制韧性，必须通过 BDA 盘活知识 `[S04]`，且 AI 能力需与组织探索式学习实现“高—高一致性”匹配并克服组织惯性 `[S29]`。在跨企业层面，学者提出识别—分析—重构—激活四阶段 AI 架构 `[S09]`、安全—韧性—可持续数据变现框架 `[S11]`，并基于 818 对上市公司配对数据揭示双边 AI 能力受“依赖不对称”调节 `[S42]`（其余情景实证见 `[S07]` 电商与 `[S12]` 人道救援）。

技术预测主线（T2）则深入具体机器学习与深度学习算法：融合模糊逻辑、小波神经网络（WNN）、MCDM 与无代码 AI（NCAI）降低零售库存失真并识别核心 AI 驱动因素 `[S08, S18, S19, S22, S23, S24]`；针对危机后恢复的汇总分析表明，ML/AI 平均可使需求预测误差降低 10–20%、中断反应时间缩短 20–30%、交付可靠性提升 10–20% `[S36]`。更具突破性的是，学者仅利用内部运营偏差数据结合深度学习与生存分析预测关键零件缺料“存活时间（TTS）”，将半年期预测误差压低至 20 天以内（误差降低 50%）`[S26]`；同时引入可解释 AI（XAI），既从实验实证层面验证 XAI 经“透明性→敏捷决策”提升网络攻击韧性 `[S25]`，也在易腐品预测中通过客户聚类+XAI+LSTM 将 RMSE 从 238.18 显著降至 61.57 `[S27]`。

### 2.2 图神经网络与级联传播（T3，8 篇）及数字孪生恢复仿真（T4，8 篇）
围绕多级供应链复杂拓扑下的级联断链，T3 研究完成了从概念与概率图到图深度学习的跃迁：开创性将数字化与工业 4.0 引入涟漪效应分析 `[S01]`，提出数据稀缺下的鲁棒动态贝叶斯网络 `[S06]` 以及结合随机优化与离散事件仿真的医药轴辐网络重构方案（服务水平达 95.7%）`[S16]`；随后，GNN 成为破解多级“盲区”的核心引擎——将供应商盲区建模为 GNN 链路预测并用积分梯度解释 `[S10]`，构建融合产品/产能/认证的多关系知识图谱神经符号推理 `[S13]`，在汽车知识图谱上实现超越 Light-GCN/NGCF 的替代供应商推荐 `[S30]`，结合洪灾实测与 GNN+XAI 预测灾后企业销售损失 `[S31]`，并将 GNN 图状态表征直接嵌入多智能体库存控制 `[S37]`。

T4 研究则致力于构建实时映射物理流与资金流的数字孪生（SCDT）`[S05]`：在应对新冠口罩应急 `[S15]`、人道主义救援协同 `[S39]` 及“经济危机+疫情”长期叠加冲击时，孪生仿真揭示单一恢复策略存在崩溃风险，必须组合备用库存与产能扩容 `[S45]`；混合数字孪生整合仿真、ML 与数学优化更新主计划并指出下游配置高缓冲更具经济性 `[S20]`；认知数字孪生结合深度自编码器（DAE）+ OCSVM 无监督异常检测与 LSTM 恢复时间（TTR）预测 `[S28]`；前沿研究更打通“实物—金融双流”，将数字孪生与区块链结合优化疫情及赊销冲击下的营运资金与现金周转期 `[S14, S43]`。

### 2.3 强化学习动态决策（T5，7 篇）与生成式 AI / LLM 新范式（T6，7 篇）
在动态非平稳博弈决策方向（T5），研究由单智能体 Q-learning 契约优化 `[S02]` 迈向不共享私有信息的虚拟智能体协同转运 MARL `[S21]`、系统动力学+RL 不完全信息恢复策略 `[S32]`、NLP+RL 自适应事件识别（RL-SCRI）`[S33]` 及异质风险态度多智能体响应 `[S35]`；近两年代表性突破包括将可微物理守恒律嵌入分布强化学习的 PIMA-DRL（守恒误差降 87.3%、尾部风险 CVaR 降 42.1%、收敛提速 2.4 倍）`[S38]` 以及面向双碳采购的 GRACE 框架（韧性三角得分 RTS 提升 14.3%、碳排降 9.9%、恢复时间缩短 34.2%）`[S48]`。

2024–2026 年爆发的生成式 AI 与 LLM 方向（T6）正迅速重构非结构化风险感知与人机协同：LUEI 框架可仅凭事件名从新闻中挖掘前置诱因事件 `[S34]`；LARD-SC 在苹果一级供应商新闻上评测五大 LLM 并证明 GPT-4o 综合领先 `[S46]`；SCREWS 实验发现 Temperature 处于 0.4–0.7 最利分类稳定 `[S50]`；ChatGPT-4o-mini 被用于测度气候风险并证实其沿供应链拉低上下游市值 `[S47]`；UNISONE 框架将 GenAI 抽取信号转为马尔可夫转移概率并由 MIP 优化产能（维持 >90% 服务连续性且成本波动降近 20%）`[S44]`；MARS 架构通过三智能体反馈—修订闭环融合极端天气文本与结构化指标指导枢纽选址 `[S49]`，而宏观层面亦提醒需权衡区块链、数字孪生、GenAI 与量子计算带来的高能耗与网络安全隐患 `[S41]`。

---

## 3. 现有研究未完成之处与核心空白：“哪里还没有做完”

基于 50 篇文献局限性字段的交叉编码，当前方向存在五大尚未解决的系统性研究空白：

1. **主被动韧性分化与“预测—处方”闭环断层 `[S18, S19, S26, S27, S28, S40]`**：实证研究发现大数据分析对“事后被动恢复”显著而对“事前主动预防”直接效应不显著 `[S40]`，且主动/被动韧性组态路径不同 `[S18]`；技术侧大量 ML/DL 预测与异常检测模型仅输出缺料期或异常警报 `[S19, S26, S27, S28]`，尚未自动联动下游补货与寻源处方。
2. **静态图快照与高频非结构化文本信号的割裂 `[S06, S10, S13, S30, S31, S34, S49]`**：GNN 链路预测、知识图谱与灾后评估多依赖静态企业网络或年度低频财务数据 `[S06, S10, S13, S30, S31]`，而 LLM 新闻事件抽取 `[S34, S49]` 尚未自动写入动态图边权重，无法实现天级/周级风险传导重算。
3. **LLM 评测范围受限且“幻觉→硬约束优化器”敏感性未知 `[S41, S44, S46, S47, S50]`**：现有 LLM 评测受限于 120 篇一级供应商英文新闻或单模型二分类 `[S46, S50]`，缺乏跨语种检验 `[S47]`；当 GenAI 抽取信号传入 MIP 等数学求解器时 `[S44]`，文本幻觉误差如何冲击可行解稳健性以及能耗/安全代价 `[S41]` 尚缺乏定量实验。
4. **数字孪生与 MARL 脱离真实商业多级开源基准 `[S02, S05, S14, S15, S20, S21, S35, S38, S43, S45, S48]`**：大量仿真与 RL 算法依赖简化合成算例或单一企业/公共采购数据 `[S02, S15, S21, S35, S48]`，真实跨企业 ERP/资金流实时闭环 `[S05, S14, S20, S43, S45]` 与物理微分约束的通用开源评测集 `[S38]` 尚未形成。
5. **可解释性（XAI）止于事后归因与跨企业数据孤岛博弈 `[S03, S07, S11, S12, S17, S25, S29, S42]`**：大量实证仍依赖单国横截面主观问卷 `[S03, S12, S17, S29]` 或粗粒度年报词频 `[S42]`，而 XAI 仍偏重事后特征归因 `[S25]`，如何在依赖不对称下构建隐私安全的数据共享与激励相容机制 `[S07, S11, S42]` 仍待深化。

---

## 4. 面向大一商贸大数据专业的切入研究问题：“我能接着做哪一小块”

结合**商贸大数据专业（Python 数据处理、统计建模、机器学习、API 调用与商贸业务场景理解）**与**偏 AI/算法落地**偏好，建议避开需要海量企业私有 ERP 或复杂连续微分方程的重型工程，将上述五大空白精确转化为以下 **4 个低门槛、有公开数据、可快速跑通 MVP 的小研究问题**：

| 编号 | 切入小研究问题（拟定题目方向） | 对应空白及矩阵支撑 | 公开数据集与低门槛技术栈 | 大一 MVP 实验路径与产出定位 |
| :--- | :--- | :--- | :--- | :--- |
| **RQ1** | **商贸订单延迟/缺货预警的可解释 ML（LightGBM + SHAP）基准实验** | 空白 1 & 5：`[S19, S25, S26, S27, S40]` | **Kaggle DataCo Global Supply Chain**（18 万条商贸订单）；`Pandas + Scikit-learn + LightGBM + SHAP + Streamlit` | 构建交付延迟二分类特征；对比 LR/RF/LightGBM/MLP 精度；用 SHAP 识别关键前因并搭建可视预警看板（适合**大创项目/数据分析竞赛**）。 |
| **RQ2** | **基于公开供应关系图的 GNN（GCN/GAT）断供传导与隐性连边预测** | 空白 2：`[S10, S13, S30, S31]` | **SupplyGraph** 开源图数据集或公开上市公司客户—供应商关系；`NetworkX + PyTorch Geometric (GCN/GAT)` | 计算节点度/介数中心性；掩码连边与模拟节点扰动传导；消融对比“无图 MLP vs GCN vs GAT”精度提升（适合**挑战杯/算法课程设计**）。 |
| **RQ3** | **跨境商贸新闻流 LLM 风险诱因多分类与防幻觉提示词评测** | 空白 3：`[S34, S44, S46, S50]` | 自建 150–200 条中英文港口/关税/天气新闻（**GDELT/财经 RSS**）；`Python + DeepSeek/Qwen/OpenAI API + Pydantic` | 将 `[S50]` 二分类拓展为 4 类风险等级与 `[S34]` 诱因抽取；对比 `Temperature=0.1/0.5/0.8` 与 JSON 校验对 `[S46]` RVR/FIR 的改善（适合**本科生首篇短论文**）。 |
| **RQ4** | **轻量“二级分销断供沙盒 + PPO 动态补货”仿真对比实验** | 空白 4：`[S02, S14, S20, S32, S45, S48]` | 自建参数化二级“供应商—分销中心—零售商”仿真环境（无隐私门槛）；`SimPy + Gymnasium + Stable-Baselines3 (PPO)` | 模拟短/长中断叠加下的缺货与持货成本；对比 PPO 与传统 `(s, S)` 策略及上下游缓冲位点 `[S20]` 的恢复耗时（适合**供应链大赛/数模延伸**）。 |

**推荐入门路线**：大一上/下学期建议优先从 **RQ1（DataCo + LightGBM + SHAP）** 或 **RQ3（商贸新闻 + LLM API 结构化抽取评测）** 起步——无需高算力显卡即可在笔记本电脑 2–3 周内完成数据清洗、基线对比与可视化看板，再逐步向 **RQ2（PyG 图神经网络）** 或 **RQ4（PPO 仿真环境）** 进阶，构成清晰的本科科研能力阶梯。

---

## 5. 结语与证据范围声明

近十年（2018–2026）“供应链韧性 + AI/大数据”研究已从早期的组织问卷能力检验（T1），演进至可解释深度学习预测（T2）、图神经网络级联建模（T3）、数字孪生混合仿真（T4）、物理/风险感知多智能体强化学习（T5）以及大语言模型非结构化信号感知（T6）。本综述全部结论、统计分布及 4 项大一选题建议均严格限定于《01_供应链韧性AI大数据_50篇核心文献证据矩阵.xlsx》所收录的 **`[S01]`–`[S50]`** 闭环文献集合，所有缺口均具备逐篇可追溯的编号支撑。
"""

    md_path = OUT / "03_供应链韧性AI大数据_三页文献综述.md"
    md_path.write_text(md_text, encoding="utf-8")

    # Build explicit 3-page HTML structure tuned for A4 portrait exact 3 pages
    def make_review_html(font_pt: float, line_h: float, pad_mm: str) -> str:
        # Format citations nicely as styled badges or clean bracket tags
        def fmt(s: str) -> str:
            return html.escape(s)

        rq_rows_html = ""
        for rq in FRESHMAN_RQS:
            cites = ", ".join(rq["target_gaps"])
            rq_rows_html += f"""
            <tr>
              <td>{fmt(rq['rq_id'])}：{fmt(rq['title'])}</td>
              <td>{fmt(rq['gap_ref'])}<br><span class="cite">[{fmt(cites)}]</span></td>
              <td style="text-align:left;">{fmt(rq['dataset'])}<br><em>{fmt(rq['tech_stack'])}</em></td>
              <td>{fmt(rq['mvp_steps'])}（{fmt(rq['venue_fit'])}）</td>
            </tr>"""

        gaps_html = ""
        for g in CROSS_GAPS:
            cites = ", ".join(g["citations"])
            gaps_html += f"<li><strong>{fmt(g['gap_id'])}. {fmt(g['title'])}</strong> <span class='cite'>[{fmt(cites)}]</span>：{fmt(g['desc'])}</li>"

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>供应链韧性 + AI/大数据三页文献综述</title>
<style>
  @page {{
    size: A4 portrait;
    margin: {pad_mm};
  }}
  body {{
    font-family: "Microsoft YaHei", "PingFang SC", "SimSun", sans-serif;
    color: #1E293B;
    font-size: {font_pt}pt;
    line-height: {line_h};
    margin: 0;
  }}
  .page-break {{
    page-break-after: always;
    break-after: page;
  }}
  .title-block {{
    border-bottom: 2px solid #1B365D;
    padding-bottom: 5px;
    margin-bottom: 7px;
  }}
  h1 {{
    font-size: 13.8pt;
    color: #1B365D;
    margin: 0 0 4px 0;
    line-height: 1.28;
  }}
  .subtitle-meta {{
    font-size: 8.2pt;
    color: #475569;
  }}
  .abstract-box {{
    background: #F1F5F9;
    border-left: 3.5px solid #1B365D;
    padding: 6px 9px;
    margin-bottom: 7px;
    font-size: {max(8.2, font_pt - 0.5)}pt;
    text-align: justify;
  }}
  h2 {{
    font-size: 10.8pt;
    color: #1B365D;
    border-left: 3px solid #2563EB;
    padding-left: 6px;
    margin: 7px 0 4px 0;
  }}
  h3 {{
    font-size: 9.6pt;
    color: #0F172A;
    margin: 5px 0 2.5px 0;
  }}
  p {{
    margin: 0 0 4.5px 0;
    text-align: justify;
  }}
  .cite {{
    color: #1D4ED8;
    font-weight: 600;
  }}
  .kpi-strip {{
    display: flex;
    gap: 6px;
    margin: 5px 0 7px 0;
  }}
  .kpi-card {{
    flex: 1;
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    padding: 4px 6px;
    text-align: center;
  }}
  .kpi-num {{
    font-size: 10.5pt;
    font-weight: bold;
    color: #1B365D;
  }}
  .kpi-lbl {{
    font-size: 7.4pt;
    color: #475569;
  }}
  ol.gap-ol, ul.tight-ul {{
    margin: 3px 0 5px 0;
    padding-left: 16px;
  }}
  ol.gap-ol li, ul.tight-ul li {{
    margin-bottom: 4px;
    text-align: justify;
  }}
  table.rq-tbl {{
    width: 100%;
    border-collapse: collapse;
    margin: 5px 0 6px 0;
    font-size: {max(7.8, font_pt - 0.9)}pt;
    line-height: 1.34;
  }}
  table.rq-tbl th {{
    background: #1B365D;
    color: #fff;
    padding: 4.5px 5px;
    border: 1px solid #1B365D;
    text-align: center;
  }}
  table.rq-tbl td:first-child {{
    font-weight: bold;
    color: #1B365D;
    text-align: left;
  }}
  table.rq-tbl td {{
    border: 1px solid #CBD5E1;
    padding: 4.5px 5px;
    vertical-align: top;
    text-align: justify;
  }}
  table.rq-tbl tr:nth-child(even) {{
    background: #F8FAFC;
  }}
  .roadmap-box {{
    background: #EFF6FF;
    border: 1px solid #93C5FD;
    border-radius: 4px;
    padding: 6px 9px;
    margin: 5px 0;
    font-size: {max(8.1, font_pt - 0.5)}pt;
  }}
  .footer-decl {{
    margin-top: 6px;
    padding-top: 4px;
    border-top: 1px solid #CBD5E1;
    font-size: 7.8pt;
    color: #475569;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page-break">
  <div class="title-block">
    <h1>人工智能与大数据赋能供应链韧性：研究进展、核心空白与商贸大数据本科切入点（2016–2026）</h1>
    <div class="subtitle-meta">严格闭环证据文献综述 ｜ 证据基础：50 篇核心期刊文献矩阵 [S01]–[S50] ｜ 适用对象：商贸大数据专业（偏 AI/算法落地）</div>
  </div>

  <div class="abstract-box">
    <strong>摘要：</strong>面对地缘冲突、极端气候与公共卫生危机引发的供应链级联中断，如何利用大数据与人工智能（AI）增强供应链韧性已成为核心研究议题。本研究依据 OpenAlex 数据库 PRISMA 规范对 {prisma['records_screened']} 篇去重文献进行多维过滤与分层遴选，最终纳入 2018–2026 年高影响力期刊文献 <strong>50 篇（[S01]–[S50]）</strong>构建闭环证据矩阵。综述显示，当前研究沿着“实证能力机制（T1）→ 可解释 ML/DL 预警（T2）→ GNN/贝叶斯级联传播（T3）→ 数字孪生仿真恢复（T4）→ RL/MARL 动态抗扰动（T5）→ 生成式 AI 与 LLM 协同（T6）”演进；同时存在“主被动韧性分化与预测—处方断层”“静态图与非结构化文本割裂”“LLM 幻觉—优化器敏感性未知”等五大核心空白。据此，本文进一步为大一商贸大数据专业转化提出 4 个可直接跑通 MVP 的小研究问题（RQ1–RQ4）。<br>
    <strong>关键词：</strong>供应链韧性；大数据分析；图神经网络；数字孪生；强化学习；大语言模型
  </div>

  <h2>1. 引言与 PRISMA 文献筛选方法</h2>
  <p>传统依赖静态安全库存与经验判断的风险管理范式已难以应对长周期“涟漪效应”（Ripple Effect）<span class="cite">[S01, S05, S32]</span>。本研究在 OpenAlex 检索 2016–2026 年英文学术期刊，6 组复合检索式共命中 <strong>{prisma['raw_total']} 篇</strong>文献；经 DOI 与标题去重（剔除 {prisma['duplicates_removed']} 篇）后，对 <strong>{prisma['records_screened']} 篇</strong>题录开展人工与规则筛选：剔除元数据或英文摘要缺失（&lt;45 词）{prisma['excluded_missing_metadata_or_abstract']} 篇、非目标刊物或会议勘误 {prisma['excluded_non_target_venue_or_type']} 篇、偏离供应链韧性或 AI/大数据主题 {prisma['excluded_off_topic']} 篇，获得 <strong>{prisma['eligible_pool']} 篇</strong>合格候选池；再按六大技术子主题与早/中/近期分层择优，最终锁定 <strong>50 篇核心期刊文献（[S01]–[S50]）</strong>，涵盖 <em>IJPR</em>（15 篇）、<em>IJOPM / IJLM / IJPDLM / IJPE / JOM / DSS / IISE Trans / IEEE TEM</em> 等高水平期刊。全文严格实行闭环引用，<strong>不引入任何表外文献</strong>。</p>

  <div class="kpi-strip">
    <div class="kpi-card"><div class="kpi-num">{prisma['raw_total']} → {prisma['final_included']}</div><div class="kpi-lbl">PRISMA 原始命中→核心纳入</div></div>
    <div class="kpi-card"><div class="kpi-num">2018–2026</div><div class="kpi-lbl">核心矩阵发表年份跨度</div></div>
    <div class="kpi-card"><div class="kpi-num">T1–T6</div><div class="kpi-lbl">六大技术演进子主题</div></div>
    <div class="kpi-card"><div class="kpi-num">100%</div><div class="kpi-lbl">闭环矩阵引用溯源率</div></div>
  </div>

  <h2>2. 当前研究热点与进展：“大家都在做什么”</h2>
  <h3>2.1 大数据与 AI 能力的理论实证机制（T1，10 篇）</h3>
  <p>管理实证主线基于 OIPT、RBV、PBV 与动态能力理论，验证数据分析能力（DAC/BDA）通过提升信息处理能力、供应链可视性、柔性、即兴与预判能力显著强化韧性，覆盖制造业、电商、医药与人道救援场景 <span class="cite">[S03, S04, S07, S12, S17, S40]</span>。研究进一步揭示：单纯依赖过往中断制度经验反而削弱风险韧性，需 BDA 盘活知识 <span class="cite">[S04]</span>；AI 能力必须与组织探索式学习保持“高—高一致性”并克服组织惯性 <span class="cite">[S29]</span>；中小企业则依赖领导力与员工技能催化 AI 采纳 <span class="cite">[S17]</span>。在跨企业层面，学者构建“识别—分析—重构—激活”四阶段 AI 架构 <span class="cite">[S09]</span> 与安全—韧性—可持续数据变现框架 <span class="cite">[S11]</span>，并基于 818 对上市公司配对数据揭示双边 AI 能力导向受“依赖不对称”支配 <span class="cite">[S42]</span>。</p>

  <h3>2.2 机器学习、深度学习与可解释 AI（XAI）风险预测（T2，10 篇）</h3>
  <p>预测评估主线聚焦用 ML/DL 提高需求与断供预警精度：学者综合模糊逻辑、小波神经网络（WNN）、MCDM、K-means 聚类、fsQCA+ML 与无代码 AI（NCAI）识别韧性组态并抑制零售库存失真 <span class="cite">[S08, S18, S19, S22, S23, S24]</span>；跨危机汇总指出 ML/AI 平均可降低需求预测误差 10–20%、缩短反应时间 20–30%、提升交付可靠性 10–20% <span class="cite">[S36]</span>。针对数据隐私障碍，学者仅用内部运营偏差数据结合深度学习与生存分析预测关键零件“存活时间（TTS）”，半年缺料预测误差低于 20 天（降幅 50%）<span class="cite">[S26]</span>；可解释 AI（XAI）一方面被实验证实经“透明性→敏捷决策”显著提升网络攻击韧性 <span class="cite">[S25]</span>，另一方面结合客户聚类与 LSTM 将易腐品预测 RMSE 由 238.18 降至 61.57 <span class="cite">[S27]</span>。</p>

  <h3>2.3 图神经网络（GNN）与贝叶斯网络级联风险建模（T3，8 篇）</h3>
  <p>面对多级供应链隐性断链，T3 实现了从概率图向图深度学习的跃迁：开创性提出工业 4.0 与涟漪效应风险分析框架 <span class="cite">[S01]</span>，建立数据稀缺下的鲁棒动态贝叶斯网络（Robust DBN）<span class="cite">[S06]</span> 及融合 BN、随机优化与离散事件仿真的医药轴辐网络重构方案（服务水平达 95.7%）<span class="cite">[S16]</span>；近年 GNN 成为核心突破口——将多级可见性盲区转化为 GNN 链路预测并引入积分梯度可解释性 <span class="cite">[S10]</span>，构建融合产品/产能/认证的知识图谱神经符号推理 <span class="cite">[S13]</span>，在大规模汽车知识图谱上实现超越 Light-GCN/NGCF 的替代供应商推荐 <span class="cite">[S30]</span>，利用日本洪灾与交易数据结合 GNN+XAI 预测灾后销售受损并揭示地理距离效应 <span class="cite">[S31]</span>，以及将 GNN 状态表征嵌入多智能体库存控制 <span class="cite">[S37]</span>。</p>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page-break">
  <h3>2.4 数字孪生（Digital Twin）与混合仿真优化恢复（T4，8 篇）</h3>
  <p>数字孪生主线致力于打通实时状态映射与中断恢复推演：学者系统定义实时同步网络状态的供应链数字孪生（SCDT）架构 <span class="cite">[S05]</span>，并在新冠医用口罩应急调度 <span class="cite">[S15]</span>、人道救援协同 <span class="cite">[S39]</span> 及“经济衰退+疫情”长期叠加危机中验证其价值（指出单一策略面临崩溃风险，需组合备用库存与产能扩容）<span class="cite">[S45]</span>。在算法集成上，混合建模整合仿真、ML 与数学优化动态更新主计划，并发现中断下在下游节点保留更高缓冲库存比上游更具经济性 <span class="cite">[S20]</span>；认知数字孪生结合深度自编码器（DAE）+ OCSVM 无监督异常检测与 LSTM 恢复时间（TTR）预测，揭示灵敏度与误报率的权衡 <span class="cite">[S28]</span>；针对金融中断，学者更将数字孪生与区块链整合以协同调控实物库存与营运资金，显著缩短上游现金周转期 <span class="cite">[S14, S43]</span>。</p>

  <h3>2.5 强化学习（RL/MARL）与多智能体动态决策（T5，7 篇）</h3>
  <p>针对非平稳、信息不完全下的序贯决策难题，T5 由单智能体 Q-learning 契约采购优化 <span class="cite">[S02]</span> 演化至无私有信息共享的虚拟协调智能体横向转运 MARL <span class="cite">[S21]</span>、系统动力学+RL 反应式恢复策略生成 <span class="cite">[S32]</span>、NLP+RL 自适应突发风险识别（RL-SCRI）<span class="cite">[S33]</span> 及嵌入异质风险态度的分布式多智能体博弈 <span class="cite">[S35]</span>。最新算法突破集中于引入严格物理与风险约束：PIMA-DRL 将可微物质守恒律与条件风险价值（CVaR）嵌入分布强化学习，使守恒误差降 87.3%、尾部风险降 42.1%、收敛提速 2.4 倍 <span class="cite">[S38]</span>；GRACE 框架融合 GRU 预测与混合 PPO/MADDPG 求解双碳采购，在 GSA 公开数据上将韧性三角得分（RTS）提升 14.3%、碳排降 9.9%、恢复时间缩短 34.2% <span class="cite">[S48]</span>。</p>

  <h3>2.6 生成式 AI 与大语言模型（LLM）新一代风险协同（T6，7 篇）</h3>
  <p>2024–2026 年爆发的 T6 主线将研究重心拓展至非结构化文本语义与自动决策联动：LUEI 框架可仅输入事件名从新闻中挖掘前置诱因事件（CEs）<span class="cite">[S34]</span>；LARD-SC 在苹果一级供应商真实新闻上构建 RVR/PRR/FIR/RPI 评测指标，证实 GPT-4o 综合最优 <span class="cite">[S46]</span>；SCREWS 实验设计发现 Temperature 处于 0.4–0.7 最利精准风险分类 <span class="cite">[S50]</span>；ChatGPT-4o-mini 被用于量化企业气候风险并实证其沿供应链削弱上下游市值 <span class="cite">[S47]</span>。在决策闭环方面，UNISONE 框架将 GenAI 信号转为马尔可夫转移概率并交由 MIP 动态重配产能（维持 &gt;90% 服务连续性并降低成本波动近 20%）<span class="cite">[S44]</span>；MARS 三智能体反馈—修订闭环融合极端天气叙事与结构化成本/拥堵指标实现可解释物流枢纽选址 <span class="cite">[S49]</span>；宏观综述亦警示融合区块链、数字孪生、GenAI 与量子计算时的能耗与网络安全双面性 <span class="cite">[S41]</span>。</p>

  <p><strong>总体演进规律</strong>：近十年研究经历了从“<strong>管理问卷检验相关性（T1）</strong>”→“<strong>ML/GNN/DT 精准预测与拓扑推演（T2–T4）</strong>”→“<strong>MARL 自适应优化与 LLM 非结构化感知闭环（T5–T6）</strong>”的三重范式跃迁。</p>

  <h2>3. 现有研究未完成之处与核心空白：“哪里还没有做完”</h2>
  <ol class="gap-ol">
    {gaps_html}
  </ol>
</div>

<!-- ==================== PAGE 3 ==================== -->
<div>
  <h2>4. 面向大一商贸大数据专业的切入研究问题：“我能接着做哪一小块”</h2>
  <p>结合商贸大数据专业在 <strong>Python 数据分析、统计与机器学习建模、API 调用及跨境商贸业务理解</strong> 上的优势（且规避大型企业私有 ERP 门槛与复杂物理偏微分方程建模），将第 3 节五大空白精确转化为以下 <strong>4 个偏 AI/算法落地、可基于公开数据跑通 MVP 的小研究问题</strong>：</p>

  <table class="rq-tbl">
    <thead>
      <tr>
        <th style="width:22%;">小研究问题方向</th>
        <th style="width:14%;">对应空白与矩阵文献</th>
        <th style="width:27%;">公开数据集与 Python 技术栈</th>
        <th style="width:37%;">大一 MVP 实验步骤与适用成果</th>
      </tr>
    </thead>
    <tbody>
      {rq_rows_html}
    </tbody>
  </table>

  <div class="roadmap-box">
    <strong>大一实操切入路线建议（由浅入深 3 步走）：</strong><br>
    ① <strong>第 1 阶段（2–3 周快速出成果，优先选 RQ1 或 RQ3）</strong>：RQ1 仅需在笔记本运行 <code>LightGBM + SHAP</code> 处理 Kaggle 18 万条商贸订单，即可完整复现并弥补 <span class="cite">[S25, S26, S27]</span> 的可解释预测对比缺口；RQ3 只需调用 <code>DeepSeek / Qwen / OpenAI API</code> 对自建 150–200 条商贸新闻跑通 <code>Temperature</code> 消融与 JSON 结构化校验，直接扩展 <span class="cite">[S34, S46, S50]</span>。<br>
    ② <strong>第 2 阶段（进阶突破，选 RQ2）</strong>：掌握图网络基础后，用 <code>NetworkX + PyTorch Geometric</code> 在 SupplyGraph 上验证“拓扑+地理/品类属性”对断供传播预测的增益，回应 <span class="cite">[S10, S30, S31]</span>。<br>
    ③ <strong>第 3 阶段（竞赛/论文升华，选 RQ4）</strong>：基于 <code>SimPy + Gymnasium + Stable-Baselines3 (PPO)</code> 构建二级库存断供仿真沙盒，低成本验证 <span class="cite">[S20, S32, S48]</span> 提出的下游缓冲与 RL 抗扰动边界，形成完整的“预测→图谱→决策”本科科研作品集。
  </div>

  <h2>5. 结语与严格证据范围声明</h2>
  <p>AI 与大数据正推动供应链韧性研究从被动灾后恢复走向主动、动态与语义感知的智能协同，但在主被动分化 <span class="cite">[S40]</span>、动态图文融合 <span class="cite">[S10, S34]</span>、LLM 幻觉敏感性 <span class="cite">[S44, S46]</span> 与公开基准确立 <span class="cite">[S36, S48]</span> 上仍有广阔可为空间。商贸大数据专业大一学生完全可以依托公开商贸订单、开源图数据集与大模型 API，从小而实的算法基准切入，做出兼具业务解释力与代码可复现性的创新成果。</p>

  <div class="footer-decl">
    <strong>严格闭环引用声明：</strong>本综述（共三页）所有文献归纳、研究空白与选题依据均严格限定于《01_供应链韧性AI大数据_50篇核心文献证据矩阵.xlsx》所载 <strong>[S01]–[S50]</strong>（来源：OpenAlex，2018–2026 年英文高影响力期刊），全文未引入任何矩阵之外的文献或记忆推演。
  </div>
</div>

</body>
</html>"""

    # Iteratively tune CSS parameters so Edge renders EXACTLY 3 pages
    from pypdf import PdfReader
    pdf_path = OUT / "03_供应链韧性AI大数据_三页文献综述.pdf"
    html_path = TMP / "three_page_review.html"

    configs = [
        (8.8, 1.38, "12mm 13mm"),
        (8.5, 1.35, "11mm 12mm"),
        (9.1, 1.42, "12mm 13mm"),
        (8.2, 1.32, "10.5mm 11.5mm"),
        (9.4, 1.45, "13mm 14mm"),
    ]
    final_pages = 0
    for font_pt, line_h, pad_mm in configs:
        h_str = make_review_html(font_pt, line_h, pad_mm)
        html_path.write_text(h_str, encoding="utf-8")
        render_pdf(html_path, pdf_path)
        n_pages = len(PdfReader(str(pdf_path)).pages)
        print(f"Try config (font={font_pt}, lh={line_h}, pad={pad_mm}) -> {n_pages} pages")
        final_pages = n_pages
        if n_pages == 3:
            break

    if final_pages != 3:
        raise RuntimeError(f"Expected 3 pages for review PDF, got {final_pages}")
    return html_path, pdf_path


def main():
    papers = json.load(open(DATA / "papers_50_coded.json", encoding="utf-8"))
    prisma = json.load(open(DATA / "prisma_stats.json", encoding="utf-8"))
    h1, p1 = build_four_column_pdf(papers)
    h2, p2 = build_three_page_review(papers, prisma)
    print("Generated PDFs:", p1, "and", p2)


if __name__ == "__main__":
    main()
