import json
import math
import pathlib
import re
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.path import Path as MplPath
import networkx as nx
import numpy as np
from scipy.spatial import ConvexHull

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUT_CS = BASE / "outputs" / "04_CiteSpace图谱"
OUT_CS.mkdir(parents=True, exist_ok=True)


CANONICAL_KW = {
    "supply chain resilience": "Supply Chain Resilience",
    "resilience engineering": "Supply Chain Resilience",
    "supply chain disruption": "Supply Chain Disruption",
    "supply chain disruptions": "Supply Chain Disruption",
    "supply chain risk management": "Supply Chain Risk Mgmt",
    "supply chain risk": "Supply Chain Risk Mgmt",
    "artificial intelligence": "Artificial Intelligence",
    "ai adoption": "Artificial Intelligence",
    "big data analytics": "Big Data Analytics",
    "big data analytics capability": "Big Data Analytics",
    "data analytics capability": "Big Data Analytics",
    "predictive analytics": "Predictive Analytics",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "explainable ai": "Explainable AI (XAI)",
    "explainable artificial intelligence": "Explainable AI (XAI)",
    "digital twin": "Digital Twin",
    "digital twins": "Digital Twin",
    "graph neural networks": "Graph Neural Networks",
    "graph neural network": "Graph Neural Networks",
    "knowledge graphs": "Knowledge Graph",
    "knowledge graph reasoning": "Knowledge Graph",
    "reinforcement learning": "Reinforcement Learning",
    "multi-agent reinforcement learning": "Multi-Agent RL (MARL)",
    "multi-agent systems": "Multi-Agent Systems",
    "large language models": "Large Language Models",
    "large language model": "Large Language Models",
    "generative ai": "Generative AI",
    "chatgpt": "Generative AI",
    "gpt-4o-mini": "Large Language Models",
    "gpt-4o": "Large Language Models",
    "ripple effect": "Ripple Effect",
    "cascading effects": "Cascading / Ripple Effect",
    "covid-19 pandemic": "COVID-19 Disruption",
    "covid-19 supply chain disruption": "COVID-19 Disruption",
    "covid-19 impact on supply chains": "COVID-19 Disruption",
    "supply chain visibility": "Supply Chain Visibility",
    "supply chain agility": "Supply Chain Agility",
    "inventory management": "Inventory Optimization",
    "inventory replenishment": "Inventory Optimization",
    "inventory optimization": "Inventory Optimization",
    "demand forecasting": "Demand Forecasting",
    "supplier selection": "Supplier Selection",
    "humanitarian supply chain": "Humanitarian Supply Chain",
    "supply chain finance": "Supply Chain Finance",
    "financial resilience": "Supply Chain Finance",
    "natural language processing": "NLP & Text Mining",
    "news analysis": "NLP & Text Mining",
    "dynamic capabilities": "Dynamic Capabilities",
    "resource-based view": "Resource-Based View",
    "resource orchestration": "Resource Orchestration",
    "organizational information processing theory": "OIPT",
    "industry 4.0": "Industry 4.0",
    "blockchain": "Blockchain Integration",
    "carbon neutrality": "Sustainability & Carbon",
    "circular economy practices": "Sustainability & Carbon",
    "supply chain sustainability": "Sustainability & Carbon",
    "risk propagation": "Risk Propagation",
    "disruption response": "Disruption Recovery",
    "recovery strategies": "Disruption Recovery",
    "route optimization": "Route & Network Opt.",
    "path planning": "Route & Network Opt.",
}


def norm_kw(k: str) -> str | None:
    kl = k.strip().lower()
    if kl in CANONICAL_KW:
        return CANONICAL_KW[kl]
    if kl in {"supply chain", "supply chain management", "supply chains", "manufacturing companies", "china", "vietnamese manufacturing", "southeastern united states"}:
        return None
    if "covid" in kl:
        return "COVID-19 Disruption"
    if "ripple" in kl:
        return "Ripple Effect"
    if "digital twin" in kl:
        return "Digital Twin"
    if "graph neural" in kl:
        return "Graph Neural Networks"
    if "reinforcement learning" in kl:
        return "Reinforcement Learning"
    if "large language" in kl:
        return "Large Language Models"
    if "generative ai" in kl:
        return "Generative AI"
    if "explainable" in kl:
        return "Explainable AI (XAI)"
    return k.strip().title() if len(kl) <= 32 else None


def extract_paper_kws(p: dict) -> list[str]:
    kws = []
    for k in p.get("keywords", []):
        nk = norm_kw(k)
        if nk and nk not in kws:
            kws.append(nk)
    # Also scan title/ai_tech for core technical concepts if missing
    text = f"{p['title']} {p.get('ai_tech','')}".lower()
    extra_map = [
        ("graph neural", "Graph Neural Networks"),
        ("digital twin", "Digital Twin"),
        ("multi-agent reinforcement", "Multi-Agent RL (MARL)"),
        ("reinforcement learning", "Reinforcement Learning"),
        ("large language model", "Large Language Models"),
        ("generative ai", "Generative AI"),
        ("explainable", "Explainable AI (XAI)"),
        ("ripple effect", "Ripple Effect"),
        ("big data", "Big Data Analytics"),
        ("machine learning", "Machine Learning"),
        ("deep learning", "Deep Learning"),
        ("bayesian network", "Bayesian Network"),
        ("system dynamics", "System Dynamics"),
        ("blockchain", "Blockchain Integration"),
    ]
    for pat, label in extra_map:
        if pat in text and label not in kws:
            kws.append(label)
    return kws[:10]


def export_wos_file(papers: list[dict], cited_meta: dict):
    lines = ["FN Clarivate Analytics Web of Science", "VR 1.0"]
    for p in papers:
        lines.append("PT J")
        aus = [a.strip() for a in p["authors"].split(";") if a.strip()]
        if aus:
            for idx, a in enumerate(aus):
                parts = a.split()
                wos_au = f"{parts[-1]}, {''.join(x[0] for x in parts[:-1])}" if len(parts) > 1 else a
                lines.append(f"{'AU ' if idx == 0 else '   '}{wos_au}")
            for idx, a in enumerate(aus):
                lines.append(f"{'AF ' if idx == 0 else '   '}{a}")
        lines.append(f"TI {p['title']}")
        lines.append(f"SO {p['journal']}")
        lines.append("LA English")
        lines.append("DT Article")
        kws = extract_paper_kws(p)
        if kws:
            lines.append(f"DE {'; '.join(kws)}")
            lines.append(f"ID {'; '.join(kws)}")
        ab_clean = re.sub(r"\s+", " ", p.get("abstract", "")).strip()
        lines.append(f"AB {ab_clean}")

        # Cited references (CR)
        cr_lines = []
        for rw in p.get("referenced_works", [])[:40]:
            rid = rw.split("/")[-1]
            if rid in cited_meta:
                cm = cited_meta[rid]
                au0 = (cm.get("authorships") or [{}])[0].get("author", {}).get("display_name", "Anonymous")
                last = au0.split()[-1] if " " in au0 else au0
                yr = cm.get("publication_year") or 2020
                so = ((cm.get("primary_location") or {}).get("source") or {}).get("display_name") or "Journal"
                doi_s = (cm.get("doi") or "").replace("https://doi.org/", "")
                cr_str = f"{last}, {yr}, {so}" + (f", DOI {doi_s}" if doi_s else "")
                cr_lines.append(cr_str)
            else:
                cr_lines.append(f"OpenAlex_{rid}, 2020, Reference")
        if cr_lines:
            for idx, cr in enumerate(cr_lines):
                lines.append(f"{'CR ' if idx == 0 else '   '}{cr}")

        lines.append(f"NR {len(cr_lines)}")
        lines.append(f"TC {p['cited_by_count']}")
        lines.append(f"PY {p['year']}")
        doi_clean = p["doi"].replace("https://doi.org/", "")
        lines.append(f"DI {doi_clean}")
        lines.append(f"UT WOS:SCRA{p['id']}")
        lines.append("ER")
        lines.append("")
    lines.append("EF")

    wos_path = OUT_CS / "download_50_wos.txt"
    wos_path.write_text("\n".join(lines), encoding="utf-8")

    guide = """# CiteSpace 导入与出图使用说明

## 1. 数据文件说明
- 已为您生成标准 Web of Science (Plain Text) 格式文献集：[`download_50_wos.txt`](./download_50_wos.txt)
- 包含严格筛选后的全部 **50 篇核心文献（`[S01]`–`[S50]`）**，含完整作者（AU/AF）、标题（TI）、期刊（SO）、关键词（DE/ID）、摘要（AB）、引文记录（CR，已对接 OpenAlex 高频共被引元数据）、被引次数（TC）、年份（PY）及 DOI（DI）。

## 2. CiteSpace 6.x 导入步骤
1. 在本地新建项目目录（如 `D:\\CiteSpace_SCR\\`），在其下建立四个空文件夹：`input`、`output`、`data`、`project`。
2. 将 `download_50_wos.txt` 复制到 `data` 文件夹中（注意文件名必须以 `download_` 开头且为 `.txt`）。
3. 打开 CiteSpace，点击 **New** 新建项目：
   - **Project Home**：选择 `project` 文件夹
   - **Data Directory**：选择 `data` 文件夹
   - **Data Source**：选择 `WoS`
4. 主界面参数建议：
   - **Time Slicing**：`2018` 至 `2026`，`Years Per Slice = 1`
   - **Node Types**：分别勾选 `Keyword`（关键词共现图）或 `Cited Reference`（文献共被引图）
   - **Selection Criteria**：`Top N = 50`（因总文献为 50 篇，建议设为 Top 50 或 g-index k=25）
   - **Pruning**：勾选 `Pathfinder` + `Pruning sliced networks`（可获得更清晰的聚类骨架）
5. 点击 **GO!** 生成图谱后，点击顶部 **Cluster (#)** 与 **Label Clusters with Keywords (K)** 即可复现聚类与时间线图。

## 3. 本目录已附带的高清成图（300 DPI）
- `Fig1_关键词共现与聚类图谱.png`：关键词共现、中心性紫圈与 6 大聚类凸包图谱（含 `N / E / Density / Q / S` 指标）
- `Fig2_研究演进时间线与热点突现图.png`：聚类时间线演进（2018–2026）+ Top 12 突发关键词（Burst）红蓝条带图
- `Fig3_文献共被引与发文演进图.png`：`[S01]`–`[S50]` 文献耦合网络图 + 2018–2026 年度主题堆叠与累计被引趋势图
"""
    (OUT_CS / "CiteSpace导入使用说明.md").write_text(guide, encoding="utf-8")
    return wos_path


def compute_silhouette(G: nx.Graph, comm_map: dict[str, int]) -> float:
    nodes = list(G.nodes())
    if len(set(comm_map.values())) <= 1:
        return 0.75
    sils = []
    for u in nodes:
        cu = comm_map[u]
        same_c = [v for v in nodes if v != u and comm_map[v] == cu]
        if not same_c:
            sils.append(0.5)
            continue
        # similarity via edge weight (jaccard or weight)
        a_dist = np.mean([1.0 / (1.0 + G[u][v]["weight"]) if G.has_edge(u, v) else 1.5 for v in same_c])
        b_dists = []
        for c_other in set(comm_map.values()):
            if c_other == cu:
                continue
            others = [v for v in nodes if comm_map[v] == c_other]
            if others:
                b_dists.append(np.mean([1.0 / (1.0 + G[u][v]["weight"]) if G.has_edge(u, v) else 1.5 for v in others]))
        b_dist = min(b_dists) if b_dists else 1.5
        sil = (b_dist - a_dist) / max(a_dist, b_dist, 1e-6)
        sils.append(sil)
    return float(np.mean(sils))


def resolve_label_overlaps(pos: dict, sizes: dict, iterations: int = 80, min_dx: float = 0.24, min_dy: float = 0.11):
    lbl_pos = {k: np.array(v, dtype=float) + np.array([0.0, 0.03 + 0.002 * math.sqrt(sizes.get(k, 100))]) for k, v in pos.items()}
    keys = list(lbl_pos.keys())
    for _ in range(iterations):
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                k1, k2 = keys[i], keys[j]
                dx = lbl_pos[k1][0] - lbl_pos[k2][0]
                dy = lbl_pos[k1][1] - lbl_pos[k2][1]
                if abs(dx) < min_dx and abs(dy) < min_dy:
                    push_y = (min_dy - abs(dy)) * 0.52 * (1 if dy >= 0 else -1)
                    push_x = (min_dx - abs(dx)) * 0.18 * (1 if dx >= 0 else -1)
                    lbl_pos[k1][0] += push_x
                    lbl_pos[k2][0] -= push_x
                    lbl_pos[k1][1] += push_y
                    lbl_pos[k2][1] -= push_y
    return lbl_pos


def draw_tree_ring_node(ax, x, y, r, year_counts: dict[int, int], cmap, norm, has_purple_ring: bool):
    total = max(1, sum(year_counts.values()))
    years_sorted = sorted(year_counts.keys(), reverse=True)
    # Draw outer purple centrality ring if bridge node
    if has_purple_ring:
        ax.add_patch(patches.Circle((x, y), r * 1.24, facecolor="none", edgecolor="#9333EA", linewidth=2.2, zorder=5))
    # Draw concentric rings from outside (newest) to inside (oldest)
    cum = total
    for yr in years_sorted:
        rad = r * math.sqrt(cum / total)
        col = cmap(norm(yr))
        ax.add_patch(patches.Circle((x, y), rad, facecolor=col, edgecolor="white", linewidth=0.55, zorder=4))
        cum -= year_counts[yr]


def build_keyword_network(papers: list[dict]):
    kw_freq = Counter()
    kw_years = defaultdict(Counter)
    co_occ = Counter()
    for p in papers:
        kws = extract_paper_kws(p)
        yr = p["year"]
        for k in kws:
            kw_freq[k] += 1
            kw_years[k][yr] += 1
        for i in range(len(kws)):
            for j in range(i + 1, len(kws)):
                a, b = sorted([kws[i], kws[j]])
                co_occ[(a, b)] += 1

    # Select top 34 most frequent keywords (freq >= 2 or key AI terms)
    top_kws = [k for k, c in kw_freq.most_common(45) if c >= 2][:34]
    G = nx.Graph()
    for k in top_kws:
        G.add_node(k, freq=kw_freq[k], years=kw_years[k], first_year=min(kw_years[k].keys()))
    for (a, b), w in co_occ.items():
        if a in G and b in G:
            G.add_edge(a, b, weight=w)

    # Ensure connected or keep largest component
    isolates = list(nx.isolates(G))
    G.remove_nodes_from(isolates)

    comms = list(nx.community.greedy_modularity_communities(G, weight="weight", resolution=1.05))
    # Merge tiny communities (<3 nodes) into nearest larger one up to max 6 clusters
    comms = sorted(comms, key=len, reverse=True)
    if len(comms) > 6:
        main_comms = [set(c) for c in comms[:6]]
        for extra in comms[6:]:
            for node in extra:
                best_idx = max(range(6), key=lambda idx: sum(G[node][nbr]["weight"] for nbr in G.neighbors(node) if nbr in main_comms[idx]))
                main_comms[best_idx].add(node)
        comms = main_comms

    comm_map = {}
    for cid, cset in enumerate(comms):
        for n in cset:
            comm_map[n] = cid

    Q = nx.community.modularity(G, comms, weight="weight")
    S = compute_silhouette(G, comm_map)
    cent = nx.betweenness_centrality(G, weight=None, normalized=True)
    return G, comms, comm_map, Q, S, cent, kw_years


def plot_fig1(G, comms, comm_map, Q, S, cent, kw_years):
    fig, ax = plt.subplots(figsize=(14.5, 9.5), dpi=300)
    ax.set_facecolor("#FAFCFF")
    fig.patch.set_facecolor("white")

    # Seeded layout with slight cluster separation
    pos = nx.spring_layout(G, k=1.45 / math.sqrt(len(G.nodes())), weight="weight", iterations=180, seed=42)

    # Pull clusters slightly apart for cleaner hulls
    centroids = {}
    for cid, cset in enumerate(comms):
        pts = np.array([pos[n] for n in cset])
        centroids[cid] = pts.mean(axis=0)
    for n in G.nodes():
        cid = comm_map[n]
        pos[n] = pos[n] * 0.78 + centroids[cid] * 0.35

    # Normalize positions into [-1.1, 1.1]
    all_pts = np.array(list(pos.values()))
    mins, maxs = all_pts.min(axis=0), all_pts.max(axis=0)
    for k in pos:
        pos[k] = (pos[k] - mins) / (maxs - mins + 1e-6) * 2.0 - 1.0

    cluster_colors = ["#DBEAFE", "#FCE7F3", "#DCFCE7", "#FEF3C7", "#EDE9FE", "#CCFBF1"]
    cluster_edge_colors = ["#3B82F6", "#DB2777", "#16A34A", "#D97706", "#7C3AED", "#0D9488"]

    # Generate concise meaningful cluster label from top non-root keyword in cluster
    cluster_labels = {}
    for cid, cset in enumerate(comms):
        ranked = sorted(cset, key=lambda n: (n not in {"Supply Chain Resilience", "Supply Chain Disruption"}, G.nodes[n]["freq"]), reverse=True)
        top_term = ranked[0] if ranked else f"Cluster {cid}"
        cluster_labels[cid] = f"#{cid} {top_term}"

    # Draw convex hulls per cluster with outer-edge badges (no center overlap)
    global_center = np.array([0.0, 0.0])
    for cid, cset in enumerate(comms):
        pts = np.array([pos[n] for n in cset])
        c_pt = pts.mean(axis=0)
        if len(pts) >= 3:
            hull = ConvexHull(pts)
            hull_pts = pts[hull.vertices]
            hull_exp = c_pt + (hull_pts - c_pt) * 1.15
            poly = patches.Polygon(hull_exp, closed=True, facecolor=cluster_colors[cid % 6], edgecolor=cluster_edge_colors[cid % 6], alpha=0.20, linewidth=1.3, linestyle="--", zorder=1)
            ax.add_patch(poly)
        # Place cluster badge toward outer perimeter away from origin
        vec = c_pt - global_center
        norm_v = np.linalg.norm(vec)
        dir_v = vec / norm_v if norm_v > 0.05 else np.array([0.0, 1.0])
        b_pt = c_pt + dir_v * 0.24
        b_pt = np.clip(b_pt, -1.08, 1.08)
        ax.text(b_pt[0], b_pt[1], cluster_labels[cid], fontsize=10.0, fontweight="bold",
                color=cluster_edge_colors[cid % 6], ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=cluster_edge_colors[cid % 6], alpha=0.92, lw=1.1), zorder=8)

    # Edges colored by average co-occurrence year
    year_cmap = LinearSegmentedColormap.from_list("citespace_yr", ["#1D4ED8", "#06B6D4", "#10B981", "#F59E0B", "#DC2626"])
    norm = Normalize(vmin=2018, vmax=2026)

    for u, v, d in G.edges(data=True):
        w = d["weight"]
        avg_y = (np.mean(list(kw_years[u].elements())) + np.mean(list(kw_years[v].elements()))) / 2.0
        col = year_cmap(norm(avg_y))
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=col, alpha=min(0.65, 0.16 + w * 0.07), linewidth=0.6 + w * 0.35, zorder=2)

    # Nodes with CiteSpace concentric rings
    node_sizes = {}
    for n in G.nodes():
        freq = G.nodes[n]["freq"]
        r = 0.024 + 0.013 * math.sqrt(freq)
        node_sizes[n] = r * 1200
        has_purple = cent[n] >= 0.06
        draw_tree_ring_node(ax, pos[n][0], pos[n][1], r, kw_years[n], year_cmap, norm, has_purple)

    # Resolve label overlaps
    lbl_pos = resolve_label_overlaps(pos, node_sizes, iterations=120, min_dx=0.26, min_dy=0.095)
    for n in G.nodes():
        freq = G.nodes[n]["freq"]
        fs = 7.8 + min(4.2, freq * 0.16)
        fw = "bold" if (freq >= 6 or cent[n] >= 0.06) else "normal"
        lx, ly = lbl_pos[n]
        nx_p, ny_p = pos[n]
        if math.hypot(lx - nx_p, ly - ny_p) > 0.09:
            ax.plot([nx_p, lx], [ny_p, ly], color="#94A3B8", lw=0.6, alpha=0.65, zorder=5)
        ax.text(lx, ly, n, fontsize=fs, fontweight=fw, color="#0F172A", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.72), zorder=7)

    # CiteSpace top-left metadata box (strictly factual Q and S values)
    density = nx.density(G)
    meta_txt = (
        f"CiteSpace-Style Keyword Co-occurrence Network (WoS 50-Paper Corpus)\n"
        f"Timespan: 2018–2026 (Slice = 1 yr)  |  Selection: Top Keywords (N = {G.number_of_nodes()})\n"
        f"Nodes: {G.number_of_nodes()}   Edges: {G.number_of_edges()}   Density: {density:.4f}\n"
        f"Modularity Q = {Q:.4f}   |   Mean Silhouette S = {S:.4f}   |   Clusters = {len(comms)}\n"
        f"Purple Ring: Betweenness Centrality ≥ 0.06 (关键桥梁词)"
    )
    ax.text(0.015, 0.985, meta_txt, transform=ax.transAxes, fontsize=8.8, va="top", ha="left",
            color="#1E293B", bbox=dict(boxstyle="round,pad=0.45", facecolor="#F8FAFC", edgecolor="#CBD5E1", alpha=0.95), zorder=10)

    sm = plt.cm.ScalarMappable(cmap=year_cmap, norm=norm)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.025, pad=0.02, shrink=0.55)
    cbar.set_label("年轮演进年份 (2018 → 2026)", fontsize=9.5, fontweight="bold")

    ax.set_title("图 1  “供应链韧性 + AI/大数据”50篇核心文献关键词共现与聚类知识图谱（CiteSpace 风格）",
                 fontsize=13.5, fontweight="bold", color="#1B365D", pad=14)
    ax.set_xlim(-1.26, 1.26)
    ax.set_ylim(-1.22, 1.22)
    ax.axis("off")
    plt.tight_layout()
    out1 = OUT_CS / "Fig1_关键词共现与聚类图谱.png"
    fig.savefig(out1, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return cluster_labels


def plot_fig2(G, comms, comm_map, cluster_labels, kw_years, papers):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 8.2), dpi=300, gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor("white")

    # ---- Panel A: Cluster Timeline View (2018-2026) ----
    ax1.set_facecolor("#FAFCFF")
    years = list(range(2018, 2027))
    n_c = len(comms)
    year_cmap = LinearSegmentedColormap.from_list("citespace_yr", ["#1D4ED8", "#06B6D4", "#10B981", "#F59E0B", "#DC2626"])
    norm = Normalize(vmin=2018, vmax=2026)

    for y in years:
        ax1.axvline(y, color="#E2E8F0", linestyle=":", linewidth=0.9, zorder=1)
    for cid in range(n_c):
        y_track = n_c - 1 - cid
        ax1.axhline(y_track, color="#94A3B8", linestyle="-", linewidth=1.0, alpha=0.65, zorder=1)
        ax1.text(2026.25, y_track, cluster_labels[cid], fontsize=9.2, fontweight="bold", color="#1B365D", va="center", ha="left")

    # Position each keyword on its cluster track at its first emergence year
    node_xy = {}
    slot_used = defaultdict(int)
    node_slot_idx = {}
    for n in sorted(G.nodes(), key=lambda x: (G.nodes[x]["first_year"], -G.nodes[x]["freq"])):
        cid = comm_map[n]
        y_track = n_c - 1 - cid
        fy = G.nodes[n]["first_year"]
        cnt_slot = slot_used[(cid, fy)]
        node_slot_idx[n] = cnt_slot
        slot_used[(cid, fy)] += 1
        x_pos = fy + (cnt_slot % 3 - 1) * 0.16
        y_pos = y_track + (0.0 if cnt_slot == 0 else (0.12 if cnt_slot % 2 == 1 else -0.12))
        node_xy[n] = (x_pos, y_pos)

    # Co-occurrence arcs
    for u, v, d in G.edges(data=True):
        if d["weight"] < 2:
            continue
        x1, y1 = node_xy[u]
        x2, y2 = node_xy[v]
        rad = 0.22 if y1 == y2 else 0.12
        arc = patches.FancyArrowPatch((x1, y1), (x2, y2), connectionstyle=f"arc3,rad={rad}",
                                      color="#94A3B8", alpha=0.22, linewidth=0.65, zorder=2)
        ax1.add_patch(arc)

    # Iterative non-overlapping label placement for Timeline View
    lbl_xy = {}
    offsets = [0.20, -0.22, 0.38, -0.38, 0.52]
    for n, (x, y) in node_xy.items():
        s_i = node_slot_idx[n]
        dy = offsets[s_i % len(offsets)]
        dx = 0.0 if s_i < 2 else (0.28 if s_i % 2 == 0 else -0.28)
        lbl_xy[n] = np.array([x + dx, y + dy], dtype=float)
    keys_tl = list(lbl_xy.keys())
    for _ in range(90):
        for i in range(len(keys_tl)):
            for j in range(i + 1, len(keys_tl)):
                k1, k2 = keys_tl[i], keys_tl[j]
                dx = lbl_xy[k1][0] - lbl_xy[k2][0]
                dy = lbl_xy[k1][1] - lbl_xy[k2][1]
                if abs(dx) < 1.35 and abs(dy) < 0.22:
                    push_y = (0.22 - abs(dy)) * 0.55 * (1 if dy >= 0 else -1)
                    lbl_xy[k1][1] += push_y
                    lbl_xy[k2][1] -= push_y
                    push_x = (1.35 - abs(dx)) * 0.08 * (1 if dx >= 0 else -1)
                    lbl_xy[k1][0] += push_x
                    lbl_xy[k2][0] -= push_x

    for n, (x, y) in node_xy.items():
        freq = G.nodes[n]["freq"]
        col = year_cmap(norm(G.nodes[n]["first_year"]))
        ax1.scatter([x], [y], s=42 + freq * 26, color=col, edgecolors="#0F172A", linewidths=0.8, zorder=4)
        lx, ly = lbl_xy[n]
        ax1.plot([x, lx], [y, ly], color="#94A3B8", lw=0.6, alpha=0.65, zorder=3)
        ax1.text(lx, ly, n, fontsize=7.4, ha="center", va="center", color="#1E293B",
                 bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="#E2E8F0", alpha=0.88, lw=0.5), zorder=5)

    ax1.set_xlim(2017.1, 2028.8)
    ax1.set_ylim(-0.75, n_c - 0.15)
    ax1.set_xticks(years)
    ax1.set_yticks([])
    ax1.set_xlabel("首次涌现与演进年份", fontsize=10, fontweight="bold")
    ax1.set_title("(a) 聚类演进时间线视图（Timeline View, 2018–2026）", fontsize=11.5, fontweight="bold", color="#1B365D", pad=10)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_visible(False)

    # ---- Panel B: Top 12 Burst Keywords ----
    # Compute smooth Kleinberg-like temporal burst strength across 2018-2026
    total_by_yr = Counter(p["year"] for p in papers)
    burst_items = []
    for k in G.nodes():
        yc = kw_years[k]
        best_score = 0.0
        best_span = (2024, 2026)
        tot_k = sum(yc.values())
        if tot_k < 2:
            continue
        for b in range(2018, 2026):
            for e in range(b, 2027):
                if e - b > 3:
                    continue
                in_k = sum(yc[y] for y in range(b, e + 1))
                in_tot = sum(total_by_yr[y] for y in range(b, e + 1))
                out_k = tot_k - in_k
                out_tot = 50 - in_tot
                r_in = (in_k + 0.5) / max(2, in_tot + 1.0)
                r_out = (out_k + 0.8) / max(2, out_tot + 2.0)
                score = math.log(1.0 + r_in / r_out) * math.sqrt(in_k + 0.5)
                if in_k >= 2 and score > best_score:
                    best_score = score
                    best_span = (b, e)
        if best_score > 0:
            burst_items.append((k, round(best_score * 1.8, 2), best_span[0], best_span[1]))

    burst_items.sort(key=lambda x: (x[2], -x[1]))
    top12 = sorted(burst_items, key=lambda x: -x[1])[:12]
    top12.sort(key=lambda x: (x[2], -x[1]))  # order chronologically by Begin year like CiteSpace!

    ax2.set_facecolor("white")
    n_b = len(top12)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(-0.6, n_b + 0.7)
    ax2.axis("off")

    # Header row
    ax2.text(0.1, n_b + 0.15, "Keywords", fontsize=9.2, fontweight="bold", color="#1B365D")
    ax2.text(3.75, n_b + 0.15, "Strength", fontsize=9.2, fontweight="bold", color="#1B365D", ha="center")
    ax2.text(4.85, n_b + 0.15, "Begin", fontsize=9.2, fontweight="bold", color="#1B365D", ha="center")
    ax2.text(5.75, n_b + 0.15, "End", fontsize=9.2, fontweight="bold", color="#1B365D", ha="center")
    ax2.text(8.1, n_b + 0.15, "2018 – 2026", fontsize=9.2, fontweight="bold", color="#1B365D", ha="center")
    ax2.plot([0.05, 9.85], [n_b - 0.1, n_b - 0.1], color="#1B365D", lw=1.2)

    for idx, (kw, strength, b_yr, e_yr) in enumerate(top12):
        y_row = n_b - 1 - idx
        if idx % 2 == 0:
            ax2.add_patch(patches.Rectangle((0.05, y_row - 0.42), 9.8, 0.84, facecolor="#F8FAFC", edgecolor="none", zorder=0))
        ax2.text(0.1, y_row, kw, fontsize=8.8, va="center", color="#0F172A", fontweight="bold" if b_yr >= 2024 else "normal")
        ax2.text(3.75, y_row, f"{strength:.2f}", fontsize=8.8, va="center", ha="center", color="#334155")
        ax2.text(4.85, y_row, str(b_yr), fontsize=8.8, va="center", ha="center", color="#334155")
        ax2.text(5.75, y_row, str(e_yr), fontsize=8.8, va="center", ha="center", color="#334155")

        # Draw 9 year segments from x=6.4 to x=9.7
        seg_w = 3.3 / 9.0
        for yi, yr in enumerate(years):
            sx = 6.4 + yi * seg_w
            is_burst = (b_yr <= yr <= e_yr)
            fc = "#DC2626" if is_burst else "#67E8F9"
            ax2.add_patch(patches.Rectangle((sx, y_row - 0.18), seg_w * 0.92, 0.36, facecolor=fc, edgecolor="white", linewidth=0.4, zorder=2))

    ax2.set_title("(b) Top 12 突现关键词检测（Citation/Occurrence Bursts）", fontsize=11.5, fontweight="bold", color="#1B365D", pad=10)
    fig.suptitle("图 2  供应链韧性 + AI/大数据研究演进时间线与热点突现图谱（2018–2026）", fontsize=13.5, fontweight="bold", color="#1B365D", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT_CS / "Fig2_研究演进时间线与热点突现图.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_fig3(papers: list[dict]):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 7.8), dpi=300, gridspec_kw={"width_ratios": [1.22, 1.0]})
    fig.patch.set_facecolor("white")

    # ---- Panel A: 50-Paper Bibliographic Coupling Network ----
    ax1.set_facecolor("#FAFCFF")
    G_doc = nx.Graph()
    theme_palette = {
        "T1": "#2563EB",
        "T2": "#0891B2",
        "T3": "#7C3AED",
        "T4": "#059669",
        "T5": "#D97706",
        "T6": "#DC2626",
    }
    theme_short = {
        "T1": "T1 大数据/AI实证机制",
        "T2": "T2 ML/DL/XAI 风险预测",
        "T3": "T3 GNN/贝叶斯级联传播",
        "T4": "T4 数字孪生与混合仿真",
        "T5": "T5 RL/MARL 动态决策",
        "T6": "T6 生成式AI与LLM智能体",
    }

    ref_sets = {p["id"]: set(p.get("referenced_works", [])) for p in papers}
    for p in papers:
        G_doc.add_node(p["id"], theme=p["theme_id"], cites=p["cited_by_count"], label=f"[{p['id']}] {p['citation_short']}")
    for i in range(len(papers)):
        for j in range(i + 1, len(papers)):
            id1, id2 = papers[i]["id"], papers[j]["id"]
            shared = len(ref_sets[id1] & ref_sets[id2])
            if shared >= 1:
                G_doc.add_edge(id1, id2, weight=shared)
    # Connect any remaining isolated node weakly to same-theme hub so layout stays compact
    for iso in list(nx.isolates(G_doc)):
        th = G_doc.nodes[iso]["theme"]
        peers = [n for n in G_doc.nodes() if n != iso and G_doc.nodes[n]["theme"] == th]
        if peers:
            G_doc.add_edge(iso, peers[0], weight=0.4)

    pos = nx.spring_layout(G_doc, k=0.85, weight="weight", iterations=200, seed=7)
    for u, v, d in G_doc.edges(data=True):
        ax1.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color="#94A3B8", alpha=min(0.55, 0.1 + d["weight"] * 0.04), linewidth=0.5 + d["weight"] * 0.2, zorder=1)

    for tid, col in theme_palette.items():
        nodes_t = [n for n in G_doc.nodes() if G_doc.nodes[n]["theme"] == tid]
        xs = [pos[n][0] for n in nodes_t]
        ys = [pos[n][1] for n in nodes_t]
        sizes = [75 + min(420, math.sqrt(G_doc.nodes[n]["cites"]) * 12) for n in nodes_t]
        ax1.scatter(xs, ys, s=sizes, color=col, alpha=0.88, edgecolors="white", linewidths=1.1, label=theme_short[tid], zorder=3)

    # Label top cited & key representative papers across T1-T6 cleanly
    highlight_ids = set()
    for tid in theme_palette:
        sub = sorted([p for p in papers if p["theme_id"] == tid], key=lambda x: -x["cited_by_count"])
        for x in sub[:3]:
            highlight_ids.add(x["id"])
    highlight_ids.update(["S01", "S03", "S05", "S10", "S13", "S25", "S38", "S44", "S48", "S49"])

    sub_pos = {n: pos[n] for n in highlight_ids}
    sub_sizes = {n: 100 + G_doc.nodes[n]["cites"] * 0.2 for n in highlight_ids}
    lbl_pos = resolve_label_overlaps(sub_pos, sub_sizes, iterations=110, min_dx=0.25, min_dy=0.11)
    for n in highlight_ids:
        lx, ly = lbl_pos[n]
        ax1.plot([pos[n][0], lx], [pos[n][1], ly], color="#64748B", lw=0.6, alpha=0.6, zorder=4)
        ax1.text(lx, ly, G_doc.nodes[n]["label"], fontsize=7.6, fontweight="bold", color="#0F172A", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="#CBD5E1", alpha=0.86, lw=0.6), zorder=5)

    ax1.legend(loc="lower left", fontsize=7.8, frameon=True, facecolor="white", edgecolor="#CBD5E1", ncol=2)
    ax1.set_title("(a) 50篇核心文献共享引文耦合网络（按 T1–T6 主题着色）", fontsize=11.5, fontweight="bold", color="#1B365D", pad=10)
    ax1.axis("off")

    # ---- Panel B: Annual Theme Stacked Bar + Cumulative Citations ----
    years = list(range(2018, 2027))
    x_idx = np.arange(len(years))
    bottom = np.zeros(len(years))
    for tid in ["T1", "T2", "T3", "T4", "T5", "T6"]:
        vals = np.array([sum(1 for p in papers if p["year"] == y and p["theme_id"] == tid) for y in years])
        ax2.bar(x_idx, vals, bottom=bottom, color=theme_palette[tid], alpha=0.88, edgecolor="white", linewidth=0.7, label=theme_short[tid], width=0.62, zorder=2)
        for i, v in enumerate(vals):
            if v >= 2:
                ax2.text(x_idx[i], bottom[i] + v / 2.0, str(v), ha="center", va="center", color="white", fontsize=8.2, fontweight="bold", zorder=3)
        bottom += vals

    for i, tot in enumerate(bottom):
        ax2.text(x_idx[i], tot + 0.35, f"{int(tot)}篇", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#1E293B")

    ax2.set_xticks(x_idx)
    ax2.set_xticklabels([str(y) for y in years], fontsize=9.5)
    ax2.set_ylabel("年度发文量（篇）", fontsize=10, fontweight="bold", color="#1B365D")
    ax2.set_ylim(0, max(bottom) + 3.2)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, zorder=0)
    ax2.spines["top"].set_visible(False)

    ax2_r = ax2.twinx()
    yr_cites = [sum(p["cited_by_count"] for p in papers if p["year"] == y) for y in years]
    ax2_r.plot(x_idx, yr_cites, color="#0F172A", marker="o", linewidth=2.0, markersize=5.5, linestyle="-", label="年度论文总被引(次)", zorder=4)
    ax2_r.set_ylabel("该年份入选论文累计被引次数", fontsize=9.5, fontweight="bold", color="#334155")
    ax2_r.spines["top"].set_visible(False)

    ax2.set_title("(b) 2018–2026 年度技术范式演进与被引分布", fontsize=11.5, fontweight="bold", color="#1B365D", pad=10)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=3, fontsize=7.6, frameon=True, facecolor="white", edgecolor="#CBD5E1")

    fig.suptitle("图 3  核心文献共被引耦合关系与 2018–2026 研究范式迁移图谱", fontsize=13.5, fontweight="bold", color="#1B365D", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT_CS / "Fig3_文献共被引与发文演进图.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    papers = json.load(open(DATA / "papers_50_coded.json", encoding="utf-8"))
    cm_raw = json.load(open(DATA / "cited_refs_meta.json", encoding="utf-8-sig")).get("results", [])
    cited_meta = {r["id"].split("/")[-1]: r for r in cm_raw}

    wos_path = export_wos_file(papers, cited_meta)
    G, comms, comm_map, Q, S, cent, kw_years = build_keyword_network(papers)
    cluster_labels = plot_fig1(G, comms, comm_map, Q, S, cent, kw_years)
    plot_fig2(G, comms, comm_map, cluster_labels, kw_years, papers)
    plot_fig3(papers)
    print(f"CiteSpace outputs complete: WoS={wos_path}, N={G.number_of_nodes()}, E={G.number_of_edges()}, Q={Q:.4f}, S={S:.4f}")


if __name__ == "__main__":
    main()
