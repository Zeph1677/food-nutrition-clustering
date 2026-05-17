"""
COMP4702 Assignment 1: Nutrient Profile Analysis using K-Means Clustering
Author: Haoyun Jiang (Student ID: 49109706)
Date: April 2026

This script performs clustering analysis on the AFCD Release 3 Nutrient Profiles dataset.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score
import warnings
import os
from pathlib import Path

warnings.filterwarnings('ignore')

# Set plotting style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# ============================================================================
# FILE PATH CONFIGURATION
# ============================================================================

# Define project root and file paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "Code" / "Data"
FIGURE_DIR = PROJECT_ROOT / "Code" / "Figure"
INPUT_FILE = PROJECT_ROOT / "AFCD Release 3 - Nutrient profiles.xlsx"
OUTPUT_CSV = DATA_DIR / "cluster_assignments.csv"

# Create output directories if they don't exist
FIGURE_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

print(f"Project Root: {PROJECT_ROOT}")
print(f"Input File: {INPUT_FILE}")
print(f"Output Directory: {DATA_DIR}")
print(f"Figure Directory: {FIGURE_DIR}\n")

# ============================================================================
# 1. DATA LOADING AND PREPROCESSING
# ============================================================================

print("=" * 80)
print("STEP 1: DATA LOADING AND PREPROCESSING")
print("=" * 80)

# Load the dataset
file_path = str(INPUT_FILE)
df = pd.read_excel(file_path, sheet_name='All solids & liquids per 100 g', header=0)

# Remove the header row embedded in the data
if df.iloc[0, 0] == 'Public Food Key':
    df = df.iloc[1:].reset_index(drop=True)

# Rename columns for clarity
df.columns = ['Food_Key', 'Classification'] + [f'Nutrient_{i}' for i in range(len(df.columns)-2)]

print(f"Original dataset shape: {df.shape}")
print(f"First few foods:")
print(df[['Food_Key', 'Classification']].head(10))

# Convert numeric columns to float
numeric_cols = df.columns[2:]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Data cleaning summary
print(f"\nData types after conversion:")
print(f"  Object columns: {len(df.select_dtypes(include='object').columns)}")
print(f"  Numeric columns: {len(df.select_dtypes(include=[np.number]).columns)}")

# Handle missing values - remove rows with >50% missing values
initial_rows = len(df)
missing_pct = df[numeric_cols].isnull().sum(axis=1) / len(numeric_cols)
df = df[missing_pct < 0.5].reset_index(drop=True)
print(f"\nRows retained after filtering (missing < 50%): {len(df)} (removed {initial_rows - len(df)})")

# For clustering, fill remaining NaNs with mean of each column
for col in numeric_cols:
    df[col].fillna(df[col].mean(), inplace=True)

print(f"\nMissing values after imputation: {df[numeric_cols].isnull().sum().sum()}")

# ============================================================================
# 2. FEATURE SELECTION AND STANDARDIZATION
# ============================================================================

print("\n" + "=" * 80)
print("STEP 2: FEATURE SELECTION AND STANDARDIZATION")
print("=" * 80)

# Use all numeric columns as features
X = df[numeric_cols].values

# Remove columns with zero variance
variance = np.var(X, axis=0)
non_zero_var_mask = variance > 0
X = X[:, non_zero_var_mask]
selected_cols = numeric_cols[non_zero_var_mask]

print(f"Features with non-zero variance: {X.shape[1]} (removed {len(numeric_cols) - X.shape[1]})")

# Standardization
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

print(f"Scaled data shape: {X_scaled.shape}")
print(f"Standardization complete - mean ~0, std ~1:")
print(f"  Mean: {X_scaled.mean(axis=0)[:5].round(4)}")
print(f"  Std:  {X_scaled.std(axis=0)[:5].round(4)}")

# ============================================================================
# 3. DIMENSIONALITY REDUCTION (PCA)
# ============================================================================

print("\n" + "=" * 80)
print("STEP 3: DIMENSIONALITY REDUCTION WITH PCA")
print("=" * 80)

# Apply PCA
pca = PCA()
X_pca = pca.fit_transform(X_scaled)

# Calculate explained variance
exp_var_ratio = pca.explained_variance_ratio_
cumsum_var = np.cumsum(exp_var_ratio)

print(f"PCA Results:")
print(f"  Total components: {len(pca.components_)}")
print(f"  Explained variance by first 5 PCs: {exp_var_ratio[:5].round(4)}")
print(f"  Cumulative explained variance (first 10 PCs): {cumsum_var[9]:.4f}")

# For further analysis, keep components that explain ~95% variance
n_components_95 = np.argmax(cumsum_var >= 0.95) + 1
print(f"  Components needed for 95% variance: {n_components_95}")

# Use first 20 components for clustering (or less if dataset is smaller)
n_components = min(20, n_components_95)
X_pca_reduced = X_pca[:, :n_components]
print(f"  Using {n_components} components for clustering (explains {cumsum_var[n_components-1]:.4f} variance)")

# ============================================================================
# 4. OPTIMAL K ANALYSIS (ELBOW METHOD & SILHOUETTE)
# ============================================================================

print("\n" + "=" * 80)
print("STEP 4: DETERMINE OPTIMAL NUMBER OF CLUSTERS")
print("=" * 80)

inertias = []
silhouette_scores = []
K_range = range(2, 11)

for k in K_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(X_pca_reduced)
    inertias.append(kmeans.inertia_)
    sil_score = silhouette_score(X_pca_reduced, kmeans.labels_)
    silhouette_scores.append(sil_score)
    print(f"  K={k}: Inertia={kmeans.inertia_:.2f}, Silhouette={sil_score:.4f}")

# Find optimal K (highest silhouette score)
optimal_k_silhouette = K_range[np.argmax(silhouette_scores)]
print(f"\nOptimal K (based on Silhouette Score): {optimal_k_silhouette}")

# ============================================================================
# 5. K-MEANS CLUSTERING
# ============================================================================

print("\n" + "=" * 80)
print("STEP 5: K-MEANS CLUSTERING")
print("=" * 80)

# Use optimal K
best_k = optimal_k_silhouette
kmeans_final = KMeans(n_clusters=best_k, random_state=42, n_init=10)
cluster_labels = kmeans_final.fit_predict(X_pca_reduced)

# Clustering metrics
sil_score_final = silhouette_score(X_pca_reduced, cluster_labels)
ch_score_final = calinski_harabasz_score(X_pca_reduced, cluster_labels)

print(f"Final K-Means Results (K={best_k}):")
print(f"  Silhouette Score: {sil_score_final:.4f}")
print(f"  Calinski-Harabasz Index: {ch_score_final:.2f}")
print(f"  Cluster distribution:")
unique, counts = np.unique(cluster_labels, return_counts=True)
for u, c in zip(unique, counts):
    print(f"    Cluster {u}: {c} items ({100*c/len(cluster_labels):.1f}%)")

# Add cluster labels to original dataframe
df['Cluster'] = cluster_labels

# ============================================================================
# 6. VISUALIZATION: ELBOW CURVE & SILHOUETTE
# ============================================================================

print("\n" + "=" * 80)
print("STEP 6: GENERATING VISUALIZATIONS")
print("=" * 80)

# Figure 1: Elbow curve and Silhouette
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Elbow curve
ax1.plot(K_range, inertias, 'bo-', linewidth=2, markersize=8)
ax1.set_xlabel('Number of Clusters (K)',fontsize=12)
ax1.set_ylabel('Inertia (Within-cluster sum of squares)', fontsize=12)
ax1.set_title('Elbow Method for Optimal K', fontsize=13, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.set_xticks(K_range)

# Silhouette scores
ax2.plot(K_range, silhouette_scores, 'ro-', linewidth=2, markersize=8)
ax2.set_xlabel('Number of Clusters (K)', fontsize=12)
ax2.set_ylabel('Silhouette Score', fontsize=12)
ax2.set_title('Silhouette Score Analysis', fontsize=13, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.set_xticks(K_range)
ax2.axvline(x=optimal_k_silhouette, color='g', linestyle='--', linewidth=2, label=f'Optimal K={optimal_k_silhouette}')
ax2.legend()

plt.tight_layout()
fig_path1 = FIGURE_DIR / "figure1_elbow_silhouette.png"
plt.savefig(str(fig_path1), dpi=300, bbox_inches='tight')
print(f"Saved: {fig_path1}")
plt.close()

# ============================================================================
# 7. VISUALIZATION: PCA CLUSTERS
# ============================================================================

# Figure 2: 2D PCA visualization of clusters
fig, ax = plt.subplots(figsize=(12, 8))

scatter = ax.scatter(X_pca[:, 0], X_pca[:, 1], c=cluster_labels, cmap='viridis', 
                     s=50, alpha=0.6, edgecolors='k', linewidth=0.5)

# Plot cluster centers (in 2D space)
centers_2d = kmeans_final.cluster_centers_[:, :2]
ax.scatter(centers_2d[:, 0], centers_2d[:, 1], c='red', marker='X', s=300, 
           edgecolors='black', linewidth=2, label='Centroids')

ax.set_xlabel(f'PC1 ({exp_var_ratio[0]:.1%} variance)', fontsize=12)
ax.set_ylabel(f'PC2 ({exp_var_ratio[1]:.1%} variance)', fontsize=12)
ax.set_title(f'K-Means Clustering Results (K={best_k})\nPCA 2D Projection', 
             fontsize=13, fontweight='bold')

colorbar = plt.colorbar(scatter, ax=ax, label='Cluster')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

plt.tight_layout()
fig_path2 = FIGURE_DIR / "figure2_pca_clusters_2d.png"
plt.savefig(str(fig_path2), dpi=300, bbox_inches='tight')
print(f"Saved: {fig_path2}")
plt.close()

# ============================================================================
# 8. VISUALIZATION: EXPLAINED VARIANCE
# ============================================================================

# Figure 3: PCA explained variance
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Individual variance
ax1.bar(range(1, 21), exp_var_ratio[:20], alpha=0.7, color='steelblue', edgecolor='black')
ax1.set_xlabel('Principal Component', fontsize=12)
ax1.set_ylabel('Explained Variance Ratio', fontsize=12)
ax1.set_title('Variance Explained by Each PC (First 20)', fontsize=13, fontweight='bold')
ax1.set_xticks(range(1, 21, 2))
ax1.grid(True, alpha=0.3, axis='y')

# Cumulative variance
ax2.plot(range(1, 51), cumsum_var[:50], 'b-o', linewidth=2, markersize=4)
ax2.axhline(y=0.95, color='r', linestyle='--', linewidth=2, label='95% threshold')
ax2.fill_between(range(1, 51), cumsum_var[:50], alpha=0.2)
ax2.set_xlabel('Number of Components', fontsize=12)
ax2.set_ylabel('Cumulative Explained Variance', fontsize=12)
ax2.set_title('Cumulative Explained Variance', fontsize=13, fontweight='bold')
ax2.legend(fontsize=10)
ax2.grid(True, alpha=0.3)
ax2.set_xlim(0, 50)

plt.tight_layout()
fig_path3 = FIGURE_DIR / "figure3_explained_variance.png"
plt.savefig(str(fig_path3), dpi=300, bbox_inches='tight')
print(f"Saved: {fig_path3}")
plt.close()

# ============================================================================
# 9. CLUSTER STATISTICS
# ============================================================================

print("\n" + "=" * 80)
print("STEP 7: CLUSTER CHARACTERISTICS")
print("=" * 80)

# Compute mean nutrient values for each cluster
cluster_stats = {}
for cluster_id in range(best_k):
    mask = cluster_labels == cluster_id
    cluster_data = X_scaled[mask].mean(axis=0)
    cluster_stats[cluster_id] = cluster_data

# Top features distinguishing clusters
print("\nTop 5 features distinguishing clusters:")
feature_variance = np.var([cluster_stats[k] for k in range(best_k)], axis=0)
top_features_idx = np.argsort(feature_variance)[-5:][::-1]

for idx in top_features_idx:
    print(f"  Nutrient_{idx}: variance={feature_variance[idx]:.4f}")

# ============================================================================
# 10. SAVE RESULTS AND SUMMARY
# ============================================================================

# Save cluster assignments
df[['Food_Key', 'Classification', 'Cluster']].to_csv(str(OUTPUT_CSV), index=False)
print("\n" + "=" * 80)
print("Analysis Complete!")
print("=" * 80)
print(f"Results saved:")
print(f"  - {FIGURE_DIR / 'figure1_elbow_silhouette.png'}")
print(f"  - {FIGURE_DIR / 'figure2_pca_clusters_2d.png'}")
print(f"  - {FIGURE_DIR / 'figure3_explained_variance.png'}")
print(f"  - {OUTPUT_CSV}")

# Print performance summary
print(f"\nModel Performance Summary:")
print(f"  Number of clusters: {best_k}")
print(f"  Silhouette Score: {sil_score_final:.4f}")
print(f"  Calinski-Harabasz Index: {ch_score_final:.2f}")
print(f"  PCA Components used: {n_components}")
print(f"  Variance explained: {cumsum_var[n_components-1]:.4f}")
