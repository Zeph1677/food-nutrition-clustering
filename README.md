# Food Nutrition Clustering

This repository contains COMP4702 assignment work organised by assignment number. It documents an unsupervised analysis of Australian food nutrition data from AFCD Release 3.

## Assignment Roadmap

### Practical Notebooks - Machine Learning Exercises

Directory: [COMP4702-practical-notebooks/](COMP4702-practical-notebooks/)

This directory contains the COMP4702 practical Jupyter notebooks, retained alongside the assignment archive as course learning material. Topics include supervised and unsupervised learning, PyTorch, scikit-learn, TensorFlow, and deep learning exercises.

Source and attribution:

- Original repository: [COMP4702-UQ/Pracs-notebook](https://github.com/COMP4702-UQ/Pracs-notebook)
- Imported from source commit `2022b50` on 23 September 2026.
- The original commit history is retained in this repository through the import merge commit.

Open a notebook from this directory in Jupyter Notebook, JupyterLab, VS Code, or Google Colab. Refer to [COMP4702-practical-notebooks/README.md](COMP4702-practical-notebooks/README.md) for the original setup guidance.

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

- This repository contains the COMP4702 practical notebooks and one completed assignment.
- The assignment is self-contained: `AssFile/` stores assessment materials, `Code/` stores the analysis and generated artefacts, and `SubmitFile/` contains the submitted report material.
- The source data, result tables, and figures are retained to make the submitted analysis auditable and reproducible.
- The Git history preserves the original assignment workflow and the imported practical-notebook source history. The repository was later reorganised into this course-archive format for long-term reference.
