# Food Nutrition Clustering

This repository contains COMP4702 assignment work organised by assignment number. It documents an unsupervised analysis of Australian food nutrition data from AFCD Release 3.

## Assignment Roadmap

### A1 - Unsupervised Food Nutrition Clustering

Directory: [COMP4702-A1-food-nutrition-clustering/](COMP4702-A1-food-nutrition-clustering/)

Main program:

- `analysis_clustering.py` — a reproducible clustering pipeline covering preprocessing, PCA, K-Means model selection, model comparison, sensitivity analysis, stability checks, tables, and figures.

Start here for:

- unsupervised learning on high-dimensional nutrition profiles;
- PCA-assisted K-Means clustering and cluster-number selection;
- comparisons with Gaussian mixture models, agglomerative clustering, spectral clustering, and DBSCAN.

More details: [COMP4702-A1-food-nutrition-clustering/README.md](COMP4702-A1-food-nutrition-clustering/README.md)

Run from the repository root:

```powershell
python COMP4702-A1-food-nutrition-clustering/Code/analysis_clustering.py
```

## Repository Notes

- This repository currently contains one completed COMP4702 assignment.
- The assignment is self-contained: `AssFile/` stores assessment materials, `Code/` stores the analysis and generated artefacts, and `SubmitFile/` contains the submitted report material.
- The source data, result tables, and figures are retained to make the submitted analysis auditable and reproducible.
- The Git history preserves the original assignment workflow. The repository was later reorganised into this course-archive format for long-term reference.
