"""COMP4702 Assignment 1 - Advanced Unsupervised Nutrient Clustering.

This script provides a full reproducible workflow:
1) preprocessing with KNN imputation and PCA,
2) K selection via Silhouette, Elbow, and Gap Statistic,
3) K-Means baseline plus advanced model comparison
   (GMM/BIC, Agglomerative, DBSCAN, Spectral Clustering),
4) sensitivity tests (PCA components, scalers),
5) stability analysis across random initializations,
6) visualisations: t-SNE projection, per-cluster silhouette, cluster heatmap,
7) CSV outputs for report audit.
"""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans, SpectralClustering
from sklearn.decomposition import PCA
from sklearn.impute import KNNImputer
from sklearn.manifold import TSNE
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
    silhouette_samples,
)
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

warnings.filterwarnings("ignore")
plt.style.use("seaborn-v0_8-darkgrid")
sns.set_palette("husl")

RANDOM_STATE = 42
K_RANGE = list(range(2, 11))
TARGET_PCA_COMPONENTS = 20
GMM_K_RANGE = list(range(2, 13))
GMM_COVARIANCE_TYPES = ["full", "tied", "diag", "spherical"]
GAP_STAT_B = 10          # number of Monte-Carlo reference datasets for Gap Statistic
KNN_IMPUTE_K = 5         # neighbours for KNN imputation


def evaluate_clustering(X: np.ndarray, labels: np.ndarray) -> dict:
    """Compute common clustering metrics safely."""
    unique_labels = np.unique(labels)
    if len(unique_labels) < 2:
        return {
            "silhouette": np.nan,
            "calinski_harabasz": np.nan,
            "davies_bouldin": np.nan,
            "n_clusters": len(unique_labels),
            "noise_ratio": np.nan,
        }

    return {
        "silhouette": silhouette_score(X, labels),
        "calinski_harabasz": calinski_harabasz_score(X, labels),
        "davies_bouldin": davies_bouldin_score(X, labels),
        "n_clusters": len(unique_labels),
        "noise_ratio": np.nan,
    }


def normalized_entropy(probabilities: np.ndarray) -> np.ndarray:
    """Return row-wise normalized entropy in [0, 1]."""
    clipped = np.clip(probabilities, 1e-12, 1.0)
    entropy = -(clipped * np.log(clipped)).sum(axis=1)
    max_entropy = np.log(probabilities.shape[1])
    if max_entropy <= 0:
        return np.zeros(probabilities.shape[0])
    return entropy / max_entropy


def gap_statistic(
    X: np.ndarray,
    k_range: list,
    B: int = GAP_STAT_B,
    random_state: int = RANDOM_STATE,
) -> tuple[list, list, list]:
    """Compute Gap Statistic (Tibshirani et al., 2001) for a range of K values.

    For each K, we fit K-Means on the data and on B uniform reference datasets
    drawn from the bounding box of X.  The gap is defined as:
        Gap(K) = E*[log W_k^ref] - log W_k
    where W_k is the within-cluster dispersion.  The optimal K is where
        Gap(K) >= Gap(K+1) - s_{K+1}
    (the first K satisfying this condition).

    Returns:
        gaps:    list of gap values per K
        sk:      list of standard deviation terms (std * sqrt(1 + 1/B))
        log_wks: list of log within-cluster sums for the observed data
    """
    rng = np.random.default_rng(random_state)
    X_min = X.min(axis=0)
    X_max = X.max(axis=0)

    def _log_wk(data: np.ndarray, k: int) -> float:
        km = KMeans(n_clusters=k, n_init=10, random_state=random_state)
        km.fit(data)
        wk = 0.0
        for label in range(k):
            cluster_pts = data[km.labels_ == label]
            if len(cluster_pts) > 1:
                diffs = cluster_pts - cluster_pts.mean(axis=0)
                wk += float(np.sum(diffs ** 2))
        return np.log(wk + 1e-10)

    gaps, sk, log_wks = [], [], []
    for k in k_range:
        log_wk_obs = _log_wk(X, k)
        ref_log_wks = []
        for _ in range(B):
            X_ref = rng.uniform(X_min, X_max, size=X.shape)
            ref_log_wks.append(_log_wk(X_ref, k))
        ref_mean = float(np.mean(ref_log_wks))
        ref_std = float(np.std(ref_log_wks, ddof=1))
        gaps.append(ref_mean - log_wk_obs)
        sk.append(ref_std * np.sqrt(1.0 + 1.0 / B))
        log_wks.append(log_wk_obs)
    return gaps, sk, log_wks


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "Code" / "Data"
    figure_dir = project_root / "Code" / "Figure"
    input_candidates = [
        project_root / "AFCD Release 3 - Nutrient profiles.xlsx",
        project_root / "Code" / "Data" / "AFCD Release 3 - Nutrient profiles.xlsx",
        project_root / "Data" / "AFCD Release 3 - Nutrient profiles.xlsx",
    ]
    input_file = next((p for p in input_candidates if p.exists()), input_candidates[0])

    data_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)

    output_clusters = data_dir / "cluster_assignments.csv"
    output_k_metrics = data_dir / "k_selection_metrics.csv"
    output_model_cmp = data_dir / "model_comparison.csv"
    output_no_pca_baseline = data_dir / "no_pca_baseline.csv"
    output_component_sensitivity = data_dir / "pca_component_sensitivity.csv"
    output_scaler_sensitivity = data_dir / "scaler_sensitivity.csv"
    output_stability = data_dir / "kmeans_stability.csv"
    output_cluster_profile = data_dir / "cluster_top_features.csv"
    output_gmm_selection = data_dir / "gmm_model_selection.csv"
    output_gmm_uncertainty = data_dir / "gmm_uncertainty_summary.csv"
    output_correlation_pairs = data_dir / "correlation_top_pairs.csv"
    output_gap_stat = data_dir / "gap_statistic.csv"

    print("=" * 90)
    print("COMP4702 ADVANCED UNSUPERVISED CLUSTERING PIPELINE")
    print("=" * 90)
    print(f"Project Root: {project_root}")
    print(f"Input File:   {input_file}")

    if not input_file.exists():
        raise FileNotFoundError(
            "Dataset not found in expected locations. "
            "Place AFCD xlsx under project root or Code/Data."
        )

    print("\n[1/8] Loading and preprocessing data...")
    df = pd.read_excel(
        str(input_file),
        sheet_name="All solids & liquids per 100 g",
        header=0,
    )

    if df.iloc[0, 0] == "Public Food Key":
        df = df.iloc[1:].reset_index(drop=True)

    df.columns = ["Food_Key", "Classification"] + [
        f"Nutrient_{i}" for i in range(len(df.columns) - 2)
    ]

    numeric_cols = df.columns[2:]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    initial_rows = len(df)
    missing_pct = df[numeric_cols].isnull().sum(axis=1) / len(numeric_cols)
    df = df[missing_pct < 0.5].reset_index(drop=True)

    # --- KNN Imputation (k=5) replaces simple column-mean fill ---
    # KNNImputer estimates each missing value from the k nearest neighbours
    # in feature space, preserving local nutrient co-variation rather than
    # regressing every gap to the global mean.
    print(f"  Applying KNN imputation (k={KNN_IMPUTE_K}) on "
          f"{df[numeric_cols].isnull().sum().sum()} missing values ...")
    knn_imputer = KNNImputer(n_neighbors=KNN_IMPUTE_K, weights="distance")
    X_imputed = knn_imputer.fit_transform(df[numeric_cols].to_numpy())
    # Use imputed array directly; align column names to imputed shape
    active_numeric_cols = numeric_cols[: X_imputed.shape[1]]
    X_numeric = X_imputed
    feature_var = np.var(X_numeric, axis=0)
    keep_mask = feature_var > 0
    X_numeric = X_numeric[:, keep_mask]
    selected_cols = active_numeric_cols[keep_mask]

    print(f"Rows retained: {len(df)} / {initial_rows}")
    print(f"Features retained (non-zero variance): {X_numeric.shape[1]}")

    print("\n[2/9] Standardization and PCA...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_numeric)

    pca_full = PCA()
    X_pca_full = pca_full.fit_transform(X_scaled)
    exp_var_ratio = pca_full.explained_variance_ratio_
    cumsum_var = np.cumsum(exp_var_ratio)
    n_components_95 = int(np.argmax(cumsum_var >= 0.95) + 1)
    n_components = min(TARGET_PCA_COMPONENTS, X_pca_full.shape[1])
    X_pca = X_pca_full[:, :n_components]

    print(f"PCA components for 95% variance: {n_components_95}")
    print(
        f"Using {n_components} PCs for clustering "
        f"(cumulative variance={cumsum_var[n_components - 1]:.4f})"
    )

    print("\n[3/9] Correlation structure diagnostics...")
    active_df = pd.DataFrame(X_numeric, columns=selected_cols)
    corr_matrix = active_df.corr()
    abs_corr = corr_matrix.abs()
    upper_mask = np.triu(np.ones(abs_corr.shape, dtype=bool), k=1)
    corr_pairs = (
        abs_corr.where(upper_mask)
        .stack()
        .reset_index()
        .rename(columns={"level_0": "feature_1", "level_1": "feature_2", 0: "abs_correlation"})
        .sort_values("abs_correlation", ascending=False)
        .reset_index(drop=True)
    )
    corr_pairs["correlation"] = corr_pairs.apply(
        lambda row: corr_matrix.loc[row["feature_1"], row["feature_2"]], axis=1
    )
    corr_pairs = corr_pairs[["feature_1", "feature_2", "correlation", "abs_correlation"]]
    corr_pairs.head(20).to_csv(output_correlation_pairs, index=False)

    strong_pairs_08 = int((corr_pairs["abs_correlation"] >= 0.8).sum())
    strong_pairs_07 = int((corr_pairs["abs_correlation"] >= 0.7).sum())
    top_corr_row = corr_pairs.iloc[0]
    heatmap_feature_count = min(24, len(selected_cols))
    top_var_idx = np.argsort(np.var(X_numeric, axis=0))[-heatmap_feature_count:]
    heatmap_cols = [selected_cols[idx] for idx in top_var_idx]
    heatmap_corr = active_df[heatmap_cols].corr()

    print(
        "Top correlation pair: "
        f"{top_corr_row['feature_1']} vs {top_corr_row['feature_2']} = "
        f"{top_corr_row['correlation']:.4f}"
    )
    print(
        f"Strong correlation pairs: |r|>=0.7 -> {strong_pairs_07}, "
        f"|r|>=0.8 -> {strong_pairs_08}"
    )

    print("\n[4/9] K selection for K-Means...")
    k_rows = []
    inertias = []
    silhouettes = []

    for k in K_RANGE:
        km = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=20)
        km_labels = km.fit_predict(X_pca)
        metrics = evaluate_clustering(X_pca, km_labels)
        inertias.append(km.inertia_)
        silhouettes.append(metrics["silhouette"])
        k_rows.append(
            {
                "k": k,
                "inertia": km.inertia_,
                "silhouette": metrics["silhouette"],
                "calinski_harabasz": metrics["calinski_harabasz"],
                "davies_bouldin": metrics["davies_bouldin"],
            }
        )
        print(
            f"K={k}: Inertia={km.inertia_:.2f}, "
            f"Silhouette={metrics['silhouette']:.4f}, "
            f"CH={metrics['calinski_harabasz']:.2f}"
        )

    k_metrics_df = pd.DataFrame(k_rows)
    k_metrics_df.to_csv(output_k_metrics, index=False)
    best_k = int(k_metrics_df.loc[k_metrics_df["silhouette"].idxmax(), "k"])
    print(f"Selected K from maximum silhouette: {best_k}")

    # Explicit baseline without PCA for report traceability.
    km_no_pca = KMeans(n_clusters=best_k, random_state=RANDOM_STATE, n_init=20)
    labels_no_pca = km_no_pca.fit_predict(X_scaled)
    no_pca_metrics = evaluate_clustering(X_scaled, labels_no_pca)
    pd.DataFrame(
        [
            {
                "representation": "StandardScaler_no_PCA",
                "n_features": int(X_scaled.shape[1]),
                "k": int(best_k),
                "silhouette": no_pca_metrics["silhouette"],
                "calinski_harabasz": no_pca_metrics["calinski_harabasz"],
                "davies_bouldin": no_pca_metrics["davies_bouldin"],
            }
        ]
    ).to_csv(output_no_pca_baseline, index=False)

    # --- Gap Statistic K selection (Tibshirani et al., 2001) ---
    print("\n[4b/9] Computing Gap Statistic ...")
    gaps, sk_vals, log_wks = gap_statistic(X_pca, K_RANGE, B=GAP_STAT_B)
    gap_df = pd.DataFrame({
        "k": K_RANGE,
        "gap": gaps,
        "sk": sk_vals,
        "log_wk": log_wks,
    })
    gap_df.to_csv(output_gap_stat, index=False)
    # Tibshirani criterion: smallest K s.t. Gap(K) >= Gap(K+1) - s_{K+1}
    gap_optimal_k = K_RANGE[0]
    for i in range(len(K_RANGE) - 1):
        if gaps[i] >= gaps[i + 1] - sk_vals[i + 1]:
            gap_optimal_k = K_RANGE[i]
            break
    print(f"Gap Statistic optimal K: {gap_optimal_k}  "
          f"(Silhouette-optimal K: {best_k})")

    print("\n[5/9] Training baseline K-Means and advanced comparison models...")
    kmeans_final = KMeans(n_clusters=best_k, random_state=RANDOM_STATE, n_init=20)
    labels_kmeans = kmeans_final.fit_predict(X_pca)

    print("Selecting GMM with BIC over covariance structures and component counts...")
    gmm_rows = []
    best_gmm = None
    best_bic = np.inf
    for covariance_type in GMM_COVARIANCE_TYPES:
        for gmm_components in GMM_K_RANGE:
            gmm_candidate = GaussianMixture(
                n_components=gmm_components,
                covariance_type=covariance_type,
                random_state=RANDOM_STATE,
                n_init=5,
                max_iter=300,
            )
            labels_candidate = gmm_candidate.fit_predict(X_pca)
            metrics_candidate = evaluate_clustering(X_pca, labels_candidate)
            bic = gmm_candidate.bic(X_pca)
            aic = gmm_candidate.aic(X_pca)
            gmm_rows.append(
                {
                    "covariance_type": covariance_type,
                    "n_components": gmm_components,
                    "bic": bic,
                    "aic": aic,
                    "silhouette": metrics_candidate["silhouette"],
                    "calinski_harabasz": metrics_candidate["calinski_harabasz"],
                    "davies_bouldin": metrics_candidate["davies_bouldin"],
                }
            )
            if bic < best_bic:
                best_bic = bic
                best_gmm = gmm_candidate

    gmm_selection_df = pd.DataFrame(gmm_rows).sort_values("bic").reset_index(drop=True)
    gmm_selection_df.to_csv(output_gmm_selection, index=False)

    labels_gmm = best_gmm.predict(X_pca)
    gmm_prob = best_gmm.predict_proba(X_pca)
    gmm_entropy = normalized_entropy(gmm_prob)
    gmm_max_prob = gmm_prob.max(axis=1)
    gmm_uncertainty_df = pd.DataFrame(
        [
            {
                "selected_covariance_type": best_gmm.covariance_type,
                "selected_n_components": int(best_gmm.n_components),
                "mean_max_posterior": float(gmm_max_prob.mean()),
                "median_max_posterior": float(np.median(gmm_max_prob)),
                "share_max_posterior_ge_0_8": float(np.mean(gmm_max_prob >= 0.8)),
                "mean_normalized_entropy": float(gmm_entropy.mean()),
                "median_normalized_entropy": float(np.median(gmm_entropy)),
            }
        ]
    )
    gmm_uncertainty_df.to_csv(output_gmm_uncertainty, index=False)

    agg = AgglomerativeClustering(n_clusters=best_k, linkage="ward")
    labels_agg = agg.fit_predict(X_pca)

    # --- Spectral Clustering (graph-based, captures manifold structure) ---
    print("Fitting Spectral Clustering ...")
    spectral = SpectralClustering(
        n_clusters=best_k,
        affinity="nearest_neighbors",
        n_neighbors=10,
        assign_labels="kmeans",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    labels_spectral = spectral.fit_predict(X_pca)

    # Estimate eps from k-distance profile for DBSCAN.
    nn = NearestNeighbors(n_neighbors=5)
    nn = nn.fit(X_pca)
    distances, _ = nn.kneighbors(X_pca)
    d5 = np.sort(distances[:, -1])
    eps_candidates = [
        float(np.percentile(d5, q)) for q in [70, 75, 80, 85, 90]
    ]
    eps_candidates = sorted(set(round(x, 4) for x in eps_candidates))

    best_db = None
    best_db_metric = -np.inf
    for eps in eps_candidates:
        db = DBSCAN(eps=eps, min_samples=5)
        labels_db = db.fit_predict(X_pca)
        inlier_mask = labels_db != -1
        cluster_count = len(set(labels_db)) - (1 if -1 in labels_db else 0)
        noise_ratio = float(np.mean(labels_db == -1))
        sil = np.nan
        if cluster_count >= 2 and inlier_mask.sum() > cluster_count:
            sil = silhouette_score(X_pca[inlier_mask], labels_db[inlier_mask])

        if np.isfinite(sil) and sil > best_db_metric:
            best_db_metric = sil
            best_db = {
                "eps": eps,
                "labels": labels_db,
                "silhouette": sil,
                "n_clusters": cluster_count,
                "noise_ratio": noise_ratio,
            }

    if best_db is None:
        # Fallback if all candidates are degenerate.
        db = DBSCAN(eps=float(np.percentile(d5, 85)), min_samples=5)
        labels_db = db.fit_predict(X_pca)
        best_db = {
            "eps": float(np.percentile(d5, 85)),
            "labels": labels_db,
            "silhouette": np.nan,
            "n_clusters": len(set(labels_db)) - (1 if -1 in labels_db else 0),
            "noise_ratio": float(np.mean(labels_db == -1)),
        }

    labels_dbscan = best_db["labels"]

    km_metrics = evaluate_clustering(X_pca, labels_kmeans)
    gmm_metrics = evaluate_clustering(X_pca, labels_gmm)
    agg_metrics = evaluate_clustering(X_pca, labels_agg)
    spectral_metrics = evaluate_clustering(X_pca, labels_spectral)

    model_rows = [
        {
            "model": "KMeans",
            **km_metrics,
            "ari_vs_kmeans": 1.0,
            "extra": "k-means++, n_init=20",
        },
        {
            "model": "GMM",
            **gmm_metrics,
            "ari_vs_kmeans": adjusted_rand_score(labels_kmeans, labels_gmm),
            "extra": (
                f"BIC-selected: k={best_gmm.n_components}, "
                f"cov={best_gmm.covariance_type}, "
                f"mean max p={gmm_max_prob.mean():.3f}"
            ),
        },
        {
            "model": "Agglomerative",
            **agg_metrics,
            "ari_vs_kmeans": adjusted_rand_score(labels_kmeans, labels_agg),
            "extra": "ward linkage",
        },
        {
            "model": "Spectral",
            **spectral_metrics,
            "ari_vs_kmeans": adjusted_rand_score(labels_kmeans, labels_spectral),
            "extra": f"affinity=kNN(10), assign_labels=kmeans",
        },
        {
            "model": "DBSCAN",
            "silhouette": best_db["silhouette"],
            "calinski_harabasz": np.nan,
            "davies_bouldin": np.nan,
            "n_clusters": best_db["n_clusters"],
            "noise_ratio": best_db["noise_ratio"],
            "ari_vs_kmeans": adjusted_rand_score(labels_kmeans, labels_dbscan),
            "extra": f"eps={best_db['eps']}, min_samples=5",
        },
    ]

    model_cmp_df = pd.DataFrame(model_rows)
    model_cmp_df.to_csv(output_model_cmp, index=False)

    print("Model comparison summary:")
    print(model_cmp_df[["model", "silhouette", "n_clusters", "ari_vs_kmeans", "noise_ratio"]])
    print(
        "Selected GMM: "
        f"k={best_gmm.n_components}, cov={best_gmm.covariance_type}, "
        f"mean max posterior={gmm_max_prob.mean():.4f}, "
        f"mean normalized entropy={gmm_entropy.mean():.4f}"
    )

    print("\n[6/9] Sensitivity analysis (PCA components and scaler choice)...")
    component_rows = []
    for n_comp in [5, 10, 15, 20, 30, 50]:
        if n_comp > X_pca_full.shape[1]:
            continue
        X_test = X_pca_full[:, :n_comp]
        km = KMeans(n_clusters=best_k, random_state=RANDOM_STATE, n_init=20)
        labels = km.fit_predict(X_test)
        metrics = evaluate_clustering(X_test, labels)
        component_rows.append(
            {
                "n_components": n_comp,
                "variance_explained": float(cumsum_var[n_comp - 1]),
                "silhouette": metrics["silhouette"],
            }
        )
    component_df = pd.DataFrame(component_rows)
    component_df.to_csv(output_component_sensitivity, index=False)

    scaler_rows = []
    scaler_candidates = {
        "StandardScaler": StandardScaler(),
        "MinMaxScaler": MinMaxScaler(),
        "RobustScaler": RobustScaler(),
    }
    for scaler_name, scaler_obj in scaler_candidates.items():
        X_alt = scaler_obj.fit_transform(X_numeric)
        X_alt_pca = PCA(n_components=n_components, random_state=RANDOM_STATE).fit_transform(X_alt)
        km = KMeans(n_clusters=best_k, random_state=RANDOM_STATE, n_init=20)
        labels_alt = km.fit_predict(X_alt_pca)
        m = evaluate_clustering(X_alt_pca, labels_alt)
        scaler_rows.append(
            {
                "scaler": scaler_name,
                "silhouette": m["silhouette"],
                "calinski_harabasz": m["calinski_harabasz"],
                "davies_bouldin": m["davies_bouldin"],
            }
        )
    scaler_df = pd.DataFrame(scaler_rows)
    scaler_df.to_csv(output_scaler_sensitivity, index=False)

    print("\n[7/9] K-Means stability analysis over random seeds...")
    stability_rows = []
    base_labels = labels_kmeans
    for seed in range(30):
        km = KMeans(n_clusters=best_k, random_state=seed, n_init=20)
        labels_seed = km.fit_predict(X_pca)
        ari = adjusted_rand_score(base_labels, labels_seed)
        sil = silhouette_score(X_pca, labels_seed)
        stability_rows.append({"seed": seed, "ari_vs_seed42": ari, "silhouette": sil})

    stability_df = pd.DataFrame(stability_rows)
    stability_df.to_csv(output_stability, index=False)
    print(
        "Stability ARI (vs seed=42): "
        f"mean={stability_df['ari_vs_seed42'].mean():.4f}, "
        f"std={stability_df['ari_vs_seed42'].std():.4f}, "
        f"min={stability_df['ari_vs_seed42'].min():.4f}"
    )

    print("\n[8/9] Cluster profiling and export files...")
    centers_in_scaled_space = (
        kmeans_final.cluster_centers_ @ pca_full.components_[:n_components, :]
    ) + pca_full.mean_
    cluster_centers_original = scaler.inverse_transform(centers_in_scaled_space)
    global_mean = X_numeric.mean(axis=0)
    feature_delta = np.abs(cluster_centers_original - global_mean)

    profile_rows = []
    for c in range(best_k):
        top_idx = np.argsort(feature_delta[c])[-5:][::-1]
        for rank, idx in enumerate(top_idx, start=1):
            profile_rows.append(
                {
                    "cluster": c,
                    "rank": rank,
                    "feature": str(selected_cols[idx]),
                    "abs_deviation": float(feature_delta[c, idx]),
                }
            )
    profile_df = pd.DataFrame(profile_rows)
    profile_df.to_csv(output_cluster_profile, index=False)

    # Add labels to output table for auditing/report use.
    df["Cluster_KMeans"] = labels_kmeans
    df["Cluster_GMM"] = labels_gmm
    df["Cluster_Agglomerative"] = labels_agg
    df["Cluster_Spectral"] = labels_spectral
    df["Cluster_DBSCAN"] = labels_dbscan
    df[[
        "Food_Key",
        "Classification",
        "Cluster_KMeans",
        "Cluster_GMM",
        "Cluster_Agglomerative",
        "Cluster_Spectral",
        "Cluster_DBSCAN",
    ]].to_csv(output_clusters, index=False)

    print("\n[9/9] Generating figures...")
    # Figure 1: Elbow + silhouette
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    ax1.plot(K_RANGE, inertias, "bo-", linewidth=2, markersize=7)
    ax1.set_xlabel("Number of Clusters (K)")
    ax1.set_ylabel("Inertia (WSS)")
    ax1.set_title("Elbow Method for Optimal K", fontweight="bold")
    ax1.set_xticks(K_RANGE)

    ax2.plot(K_RANGE, silhouettes, "ro-", linewidth=2, markersize=7)
    ax2.axvline(best_k, color="green", linestyle="--", linewidth=2, label=f"Optimal K={best_k}")
    ax2.set_xlabel("Number of Clusters (K)")
    ax2.set_ylabel("Silhouette Score")
    ax2.set_title("Silhouette Score Analysis", fontweight="bold")
    ax2.set_xticks(K_RANGE)
    ax2.legend()
    plt.tight_layout()
    plt.savefig(figure_dir / "figure1_elbow_silhouette.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 2: PCA scatter with KMeans labels
    fig, ax = plt.subplots(figsize=(12, 8))
    scatter = ax.scatter(
        X_pca_full[:, 0],
        X_pca_full[:, 1],
        c=labels_kmeans,
        cmap="viridis",
        s=50,
        alpha=0.65,
        edgecolors="k",
        linewidth=0.4,
    )
    centers_2d = kmeans_final.cluster_centers_[:, :2]
    ax.scatter(
        centers_2d[:, 0],
        centers_2d[:, 1],
        c="red",
        marker="X",
        s=280,
        edgecolors="black",
        linewidth=1.8,
        label="Centroids",
    )
    ax.set_xlabel(f"PC1 ({exp_var_ratio[0]:.1%} variance)")
    ax.set_ylabel(f"PC2 ({exp_var_ratio[1]:.1%} variance)")
    ax.set_title(f"K-Means Clustering Results (K={best_k})\nPCA 2D Projection", fontweight="bold")
    plt.colorbar(scatter, ax=ax, label="Cluster")
    ax.legend()
    plt.tight_layout()
    plt.savefig(figure_dir / "figure2_pca_clusters_2d.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 3: explained variance
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    upper = min(20, len(exp_var_ratio))
    ax1.bar(range(1, upper + 1), exp_var_ratio[:upper], color="steelblue", alpha=0.75)
    ax1.set_xlabel("Principal Component")
    ax1.set_ylabel("Explained Variance Ratio")
    ax1.set_title("Variance Explained by Each PC (First 20)", fontweight="bold")

    upper_cum = min(50, len(cumsum_var))
    xvals = np.arange(1, upper_cum + 1)
    ax2.plot(xvals, cumsum_var[:upper_cum], "b-o", linewidth=2, markersize=4)
    ax2.axhline(0.95, color="red", linestyle="--", linewidth=2, label="95% threshold")
    ax2.fill_between(xvals, cumsum_var[:upper_cum], alpha=0.2)
    ax2.set_xlabel("Number of Components")
    ax2.set_ylabel("Cumulative Explained Variance")
    ax2.set_title("Cumulative Explained Variance", fontweight="bold")
    ax2.legend()
    plt.tight_layout()
    plt.savefig(figure_dir / "figure3_explained_variance.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 4: model silhouette comparison
    fig, ax = plt.subplots(figsize=(8, 5))
    plot_df = model_cmp_df.copy()
    ax.bar(
        plot_df["model"],
        plot_df["silhouette"],
        color=["#2E86AB", "#A23B72", "#F18F01", "#6C757D", "#1B998B"],
    )
    ax.set_title("Silhouette Comparison Across Clustering Models", fontweight="bold")
    ax.set_ylabel("Silhouette Score")
    ax.set_xlabel("Model")
    plt.tight_layout()
    plt.savefig(figure_dir / "figure4_model_comparison.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 5: stability histogram
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(stability_df["ari_vs_seed42"], bins=12, color="#2E8B57", alpha=0.8, edgecolor="black")
    ax.set_title("K-Means Stability Across Random Seeds", fontweight="bold")
    ax.set_xlabel("ARI vs Seed 42")
    ax.set_ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(figure_dir / "figure5_kmeans_stability.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 6: feature correlation heatmap
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(
        heatmap_corr,
        cmap="coolwarm",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        ax=ax,
        cbar_kws={"label": "Pearson correlation"},
    )
    ax.set_title(
        "Correlation Heatmap of High-Variance Nutrient Features",
        fontweight="bold",
    )
    plt.xticks(rotation=90, fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    plt.savefig(figure_dir / "figure6_correlation_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 7: t-SNE 2D projection coloured by K-Means labels
    print("  Computing t-SNE embedding (perplexity=30, 1000 iterations) ...")
    tsne = TSNE(
        n_components=2,
        perplexity=30,
        n_iter=1000,
        random_state=RANDOM_STATE,
        init="pca",
        learning_rate="auto",
    )
    X_tsne = tsne.fit_transform(X_pca)
    fig, ax = plt.subplots(figsize=(10, 7))
    scatter_t = ax.scatter(
        X_tsne[:, 0],
        X_tsne[:, 1],
        c=labels_kmeans,
        cmap="tab10",
        s=40,
        alpha=0.75,
        edgecolors="k",
        linewidth=0.3,
    )
    plt.colorbar(scatter_t, ax=ax, label="K-Means Cluster")
    ax.set_xlabel("t-SNE Dimension 1")
    ax.set_ylabel("t-SNE Dimension 2")
    ax.set_title(
        f"t-SNE Projection of {best_k}-Cluster K-Means Assignments\n"
        "(non-linear embedding of 20-PC space)",
        fontweight="bold",
    )
    plt.tight_layout()
    plt.savefig(figure_dir / "figure7_tsne_clusters.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 8: Per-cluster silhouette width bar chart
    sample_sil = silhouette_samples(X_pca, labels_kmeans)
    fig, ax = plt.subplots(figsize=(10, 7))
    y_lower = 10
    n_clusters = best_k
    cluster_colors = cm.nipy_spectral(np.linspace(0, 1, n_clusters))
    for c in range(n_clusters):
        c_sil = np.sort(sample_sil[labels_kmeans == c])
        size_c = len(c_sil)
        y_upper = y_lower + size_c
        ax.fill_betweenx(
            np.arange(y_lower, y_upper),
            0,
            c_sil,
            facecolor=cluster_colors[c],
            edgecolor=cluster_colors[c],
            alpha=0.7,
        )
        ax.text(-0.05, y_lower + 0.5 * size_c, str(c), fontsize=9)
        y_lower = y_upper + 10

    ax.axvline(x=silhouette_score(X_pca, labels_kmeans), color="red",
               linestyle="--", linewidth=2, label="Mean silhouette")
    ax.set_xlabel("Silhouette coefficient")
    ax.set_ylabel("Cluster")
    ax.set_title(
        f"Per-Cluster Silhouette Widths (K={best_k})\nEach bar = one food item",
        fontweight="bold",
    )
    ax.legend()
    ax.set_yticks([])
    plt.tight_layout()
    plt.savefig(figure_dir / "figure8_silhouette_widths.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 9: Cluster mean profile heatmap (top 20 most-discriminating features)
    cluster_means_df = pd.DataFrame(X_scaled, columns=selected_cols)
    cluster_means_df["Cluster"] = labels_kmeans
    cluster_centroid_df = cluster_means_df.groupby("Cluster").mean()
    # Select the 20 features with the highest variance of cluster means
    feature_var_across_clusters = cluster_centroid_df.var(axis=0)
    top20_features = feature_var_across_clusters.nlargest(20).index
    heatmap_data = cluster_centroid_df[top20_features].T
    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(
        heatmap_data,
        cmap="RdYlBu_r",
        center=0,
        ax=ax,
        linewidths=0.5,
        cbar_kws={"label": "Standardised mean"},
        annot=True,
        fmt=".2f",
        annot_kws={"size": 7},
    )
    ax.set_title(
        "Cluster Mean Profile Heatmap\n"
        "(top 20 discriminating features; standardised units)",
        fontweight="bold",
    )
    ax.set_xlabel("Cluster")
    ax.set_ylabel("Nutrient Feature")
    plt.xticks(rotation=0)
    plt.yticks(fontsize=8)
    plt.tight_layout()
    plt.savefig(figure_dir / "figure9_cluster_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Figure 10: Gap Statistic curve
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.errorbar(
        gap_df["k"],
        gap_df["gap"],
        yerr=gap_df["sk"],
        fmt="go-",
        linewidth=2,
        markersize=7,
        capsize=4,
        label="Gap ± s_k",
    )
    ax.axvline(gap_optimal_k, color="purple", linestyle="--", linewidth=2,
               label=f"Gap-optimal K={gap_optimal_k}")
    ax.set_xlabel("Number of Clusters (K)")
    ax.set_ylabel("Gap Statistic")
    ax.set_title("Gap Statistic for K Selection\n(Tibshirani et al., 2001)", fontweight="bold")
    ax.legend()
    plt.tight_layout()
    plt.savefig(figure_dir / "figure10_gap_statistic.png", dpi=300, bbox_inches="tight")
    plt.close()

    print("\n" + "=" * 90)
    print("Analysis complete. Key outputs:")
    print(f"- {output_clusters}")
    print(f"- {output_k_metrics}")
    print(f"- {output_model_cmp}")
    print(f"- {output_no_pca_baseline}")
    print(f"- {output_component_sensitivity}")
    print(f"- {output_scaler_sensitivity}")
    print(f"- {output_stability}")
    print(f"- {output_cluster_profile}")
    print(f"- {output_gmm_selection}")
    print(f"- {output_gmm_uncertainty}")
    print(f"- {output_correlation_pairs}")
    print(f"- {output_gap_stat}")
    for i in range(1, 11):
        print(f"- {figure_dir / f'figure{i}_*.png'}")
    print("=" * 90)

    print("\nModel Performance Summary:")
    print(f"  Best K: {best_k}")
    print(f"  KMeans silhouette: {km_metrics['silhouette']:.4f}")
    print(f"  KMeans CH index: {km_metrics['calinski_harabasz']:.2f}")
    print(f"  KMeans DB index: {km_metrics['davies_bouldin']:.4f}")
    print(
        f"  Selected GMM: k={best_gmm.n_components}, "
        f"covariance={best_gmm.covariance_type}, "
        f"silhouette={gmm_metrics['silhouette']:.4f}"
    )
    print(f"  PCA components used: {n_components}")
    print(f"  Variance explained by used PCs: {cumsum_var[n_components - 1]:.4f}")


if __name__ == "__main__":
    main()
