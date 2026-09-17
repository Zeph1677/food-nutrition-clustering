# COMP4702 Assignment 1: Unsupervised Food Nutrition Clustering

This assignment analyses the **Australian Food Composition Database (AFCD) Release 3** without class labels. It identifies natural groups among 497 foods from their nutrition profiles and compares clustering methods using reproducible evaluation evidence.

## Assignment Overview

The analysis pipeline:

1. loads the food-nutrition data, removes unsuitable variables, imputes missing values, and standardises numeric features;
2. uses PCA to reduce dimensionality before distance-based clustering;
3. evaluates K-Means across `K = 2` to `10` using elbow, silhouette, Calinski-Harabasz, and Davies-Bouldin evidence;
4. compares K-Means with Gaussian mixture models, agglomerative clustering, spectral clustering, and DBSCAN;
5. records model-selection, sensitivity, stability, cluster-profile, and assignment results as CSV files and figures.

## Assignment Materials

| Location | Purpose |
| --- | --- |
| `AssFile/` | Assignment brief, marking rubric, supplied examples, and supporting material. |
| `Code/analysis_clustering.py` | Main reproducible analysis entry point. |
| `Code/Data/` | AFCD input workbook and generated result tables. |
| `Code/Figure/` | Generated evaluation and visualisation figures. |
| `SubmitFile/` | Submitted LaTeX report, PDF result, and personal-reflection material. |

## Key Result Artefacts

The current generated tables select a K-Means solution with **K = 7** and a silhouette score of **0.2521**. The comparison table records the following silhouette scores for the stored run:

| Model | Silhouette score |
| --- | ---: |
| K-Means | 0.2521 |
| Gaussian mixture model | 0.2345 |
| Agglomerative clustering | 0.1887 |
| Spectral clustering | 0.1507 |
| DBSCAN (inliers only) | 0.4222 |

DBSCAN uses a noise-point mechanism, so its inlier-only score is not directly equivalent to complete-partition models. The CSV artefacts and final report provide the full evidence and limitations.

## Requirements

The main script requires Python 3 with:

- `numpy`
- `pandas`
- `matplotlib`
- `seaborn`
- `scikit-learn`
- `openpyxl`

## Run the Analysis

From this assignment directory, run:

```powershell
python Code/analysis_clustering.py
```

The script reads `Code/Data/AFCD Release 3 - Nutrient profiles.xlsx` and writes analysis tables to `Code/Data/` and figures to `Code/Figure/`.

## Entry Points

- Read [the final report source](SubmitFile/49109706_JiangHaoyun_Assignment1.tex) for the submitted analysis.
- Inspect [the main pipeline](Code/analysis_clustering.py) for the implementation.
- Review [the generated model comparison](Code/Data/model_comparison.csv) and [K-selection metrics](Code/Data/k_selection_metrics.csv) for stored numerical results.
