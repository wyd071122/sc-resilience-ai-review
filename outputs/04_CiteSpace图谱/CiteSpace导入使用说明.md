# CiteSpace 导入与出图使用说明

## 1. 数据文件说明
- 已为您生成标准 Web of Science (Plain Text) 格式文献集：[`download_50_wos.txt`](file:///C:/Users/xzywxq070628/.gemini/antigravity/scratch/sc-resilience-ai-review/outputs/04_CiteSpace图谱/download_50_wos.txt)
- 包含严格筛选后的全部 **50 篇核心文献（`[S01]`–`[S50]`）**，含完整作者（AU/AF）、标题（TI）、期刊（SO）、关键词（DE/ID）、摘要（AB）、引文记录（CR，已对接 OpenAlex 高频共被引元数据）、被引次数（TC）、年份（PY）及 DOI（DI）。

## 2. CiteSpace 6.x 导入步骤
1. 在本地新建项目目录（如 `D:\CiteSpace_SCR\`），在其下建立四个空文件夹：`input`、`output`、`data`、`project`。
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
