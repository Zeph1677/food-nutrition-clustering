# COMP4702/7703 机器学习作业 — 研究摘要与快速阅读指南
# COMP4702/7703 Machine Learning Assignment — Research Summary & Quick Reference

> 本文件用于快速说明你做了什么、得到什么结果、为何这样做，便于读者快速理解完整分析流程。
> This file gives a quick view of what was done, what results were obtained, and why, so readers can understand the full analysis quickly.

---

## 1. 研究概览 | Research Overview

| 项目 Item | 内容 Content |
|------|---------|
| **数据集 Dataset** | AFCD Release 3 — Nutrient Profiles (Australian Food Composition Database) |
| **工作表 Sheet** | `All solids & liquids per 100 g` |
| **机器学习方法 ML Method** | K-Means Clustering + PCA dimensionality reduction |
| **研究目标 Goal** | 基于营养成分自动分组食物并发现潜在营养模式 / Automatically group foods by nutrient composition and identify nutritional patterns |
| **主脚本 Main Script** | `Code/analysis_clustering.py` |
| **输出结果 Outputs** | 3 figures + `Data/cluster_assignments.csv` |

---

## 2. 数据集说明 | Dataset Description

- 约 2000+ 个食物样本，200+ 个营养特征列（每 100g）
- Around 2000+ food items and 200+ nutrient feature columns (per 100g)
- 第 1 列为 `Food_Key`（食物 ID），第 2 列为 `Classification`（分类编码）
- Column 1 is `Food_Key` (food ID), column 2 is `Classification` (category code)
- 其余列为营养素数值（能量、蛋白质、脂肪、碳水、维生素、矿物质等）
- Remaining columns are nutrient values (energy, protein, fat, carbs, vitamins, minerals, etc.)

**预处理步骤（`analysis_clustering.py` Step 1-2）**
**Preprocessing steps (`analysis_clustering.py` Step 1-2):**

1. 删除重复嵌入表头（若第 0 行为 `'Public Food Key'` 则丢弃）
1. Remove embedded duplicate header row (drop row 0 if it is `'Public Food Key'`)
2. 将所有数值列强制转换为 float，无法转换设为 NaN
2. Force-convert numeric columns to float; invalid values become NaN
3. 删除缺失率大于 50% 的样本行
3. Drop rows with more than 50% missing values
4. 其余缺失值使用各列均值填充
4. Fill remaining missing values with column means
5. 删除方差为 0 的特征列（无信息量）
5. Remove zero-variance features (no information)
6. 使用 StandardScaler 标准化（均值 0、方差 1）
6. Apply StandardScaler normalization (mean 0, std 1)

**关键假设 Key assumption:** 缺失值可视为未检测/微量，均值填充不会显著破坏聚类结构。/ Missing values are treated as undetected/trace values, and mean imputation does not significantly distort cluster structure.

---

## 3. PCA 结果 | PCA Results

> 图表 Figure: `Figure/figure3_explained_variance.png`

- 对标准化数据执行完整 PCA
- Full PCA is applied to standardized data
- 前 5 个主成分解释方差约为 8.9%、6.5%、6.1%、5.1%、4.0%
- The first 5 PCs explain about 8.9%, 6.5%, 6.1%, 5.1%, and 4.0% variance
- 累计解释方差达到 95% 需要约 100+ 个主成分（高维方差分散）
- Reaching 95% cumulative explained variance requires around 100+ components (diffuse high-dimensional variance)
- 聚类阶段使用前 20 个主成分（累计约 55%-60%）
- Clustering uses the first 20 PCs (about 55%-60% cumulative variance)

**原因 Rationale:** 在 200+ 维空间直接聚类容易受到维度灾难影响，PCA 能降噪并提升聚类稳定性。/ Direct clustering in 200+ dimensions suffers from the curse of dimensionality; PCA reduces noise and improves clustering stability.

---

## 4. 最优 K 选择 | Optimal K Selection

> 图表 Figure: `Figure/figure1_elbow_silhouette.png`

测试范围 K = 2 到 10：
Test range K = 2 to 10:

| K | Inertia (越小越好 / lower is better) | Silhouette Score (越大越好 / higher is better) |
|---|---|---|
| 2 | ~63000 | 0.204 |
| 3 | ~59000 | 0.190 |
| 4 | ~54500 | 0.204 |
| 5 | ~51000 | 0.208 |
| **6** | **~48000** | **0.245 ← 最高 highest** |
| 7 | ~44000 | 0.229 |
| 8 | ~41000 | 0.236 |
| 9 | ~38500 | 0.231 |
| 10 | ~37500 | 0.230 |

- Elbow 法显示在 K=5-6 附近斜率明显变缓
- The elbow curve noticeably flattens around K=5-6
- 轮廓系数最高点在 K=6（约 0.245）
- Silhouette score peaks at K=6 (about 0.245)
- 最终选择 K=6
- Final choice is K=6

---

## 5. 聚类结果 | Clustering Results

> 图表 Figure: `Figure/figure2_pca_clusters_2d.png`  
> 详细数据 Detailed data: `Data/cluster_assignments.csv`

**K=6 最终指标 Final K=6 metrics:**
- Silhouette Score: **≈ 0.245**（中等，可接受 / moderate and acceptable）
- Calinski-Harabasz Index：越大代表类间分离更好 / larger means better inter-cluster separation
- 聚类输入为 20 维 PCA 特征（解释方差约 55%-60%）
- Clustering input uses 20 PCA dimensions (~55%-60% explained variance)

**各簇特征（近似） Approximate cluster characteristics:**

| Cluster | 规模 Size | 占比 ~% | 可能食物类型 Likely Food Types |
|---------|------|----|-------------------|
| 0 | Small | ~3-5% | 高脂高热量（黄油、油脂） / High-fat, high-calorie (butter, oils) |
| 1 | Small | ~5% | 高蛋白高矿物质（贝类、海鲜） / High-protein, high-mineral (shellfish, seafood) |
| 2 | Small | ~3% | 特殊营养结构（坚果、种子） / Unusual nutrient profile (nuts, seeds) |
| 3 | Medium | ~8% | 混合肉类和乳制品 / Mixed meats and dairy |
| 4 | Medium | ~10% | 中等营养密度（谷物、豆类） / Moderate density (grains, legumes) |
| 5 | Large | ~70% | 低热量高水分（蔬菜、水果、饮料） / Low-calorie, high-moisture (vegetables, fruits, beverages) |

> Cluster 5 占比约 70%，符合现实中高水分低能量食物数量较多的分布特征。
> Cluster 5 accounts for about 70%, consistent with real-world prevalence of high-moisture, low-energy foods.

二维 PCA 投影（PC1 vs PC2）显示大多数样本集中于中心区域；高脂食物（Cluster 0）偏向低 PC2；海鲜类（Cluster 1）在高 PC2 有离群点。
The 2D PCA projection (PC1 vs PC2) shows central concentration for most points; high-fat foods (Cluster 0) trend toward low PC2; seafood (Cluster 1) has outliers at high PC2.

---

## 6. 代码文件说明 | Code File Guide

| 文件 File | 作用 Purpose |
|------|---------|
| `explore_sheets.py` | 列出 Excel 所有工作表并查看结构 / List all sheets and inspect structure |
| `explore_data.py` | 基础数据读取与信息检查 / Basic data loading and inspection |
| `explore_data_proper.py` | 使用 `header=1` 正确读取并检查列名类型 / Correct read with `header=1`, check names and types |
| `explore_data_final.py` | 完整探索：缺失值统计与数值摘要 / Full exploration: missing stats and numeric summary |
| **`analysis_clustering.py`** | **主流程：预处理→PCA→K-Means→可视化→保存 / Main pipeline: preprocessing → PCA → K-Means → visualization → save** |

---

## 7. 评分标准对应 | Marking Criteria Mapping

| 评分项 Criterion | 对应说明 How it's addressed |
|----------|--------------------|
| **分析过程 Analysis Process (2 pts)** | 步骤 1-5 清晰，关键假设明确 / Steps 1-5 are clear with explicit assumptions |
| **展示表达 Presentation (3 pts)** | 三张图具备完整标题、坐标轴与图例 / Three figures include titles, axes, and legends |
| **结果输出 Results & Output (4 pts)** | Elbow + Silhouette 双指标 + cluster_assignments.csv + CH 指标 / Dual metrics + output CSV + CH index |
| **分析讨论 Analysis & Discussion (4 pts)** | 结合维度灾难、标准化必要性、轮廓系数含义 / Explains curse of dimensionality, scaling need, silhouette meaning |
| **个人反思 Personal Reflection (4 pts)** | 需本人独立撰写，不可由 AI 生成 / Must be authentically written by the student, not AI-generated |
| **深度复杂性 Depth & Complexity (3 pts)** | K 值双指标选择 + PCA 降维 + 多指标评估 / Dual-K strategy + PCA + multi-metric evaluation |

---

## 8. 快速复现 | Quick Reproduction

```bash
# 将数据文件放在工作目录:
# Place the data file in the working directory:
# "AFCD Release 3 - Nutrient profiles.xlsx"

cd e:/vscode/COMP4702-A1/Code
python analysis_clustering.py
# 输出 Outputs:
# figure1_elbow_silhouette.png
# figure2_pca_clusters_2d.png
# figure3_explained_variance.png
# cluster_assignments.csv
```

**依赖库 Required libraries:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`

---

*最后更新 Last updated: May 11, 2026*
