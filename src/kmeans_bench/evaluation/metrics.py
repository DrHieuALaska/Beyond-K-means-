import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from sklearn.metrics import adjusted_rand_score
from sklearn.metrics.cluster import contingency_matrix


def evaluate(dataset, indices, initial_distances, fit):
    metrics = {
        "initial_sse": float(initial_distances.sum()),
        "initial_sse_per_point": float(initial_distances.mean()),
        "final_sse": float(fit.squared_distances.sum()),
        "final_sse_per_point": float(fit.squared_distances.mean()),
        "occupied_clusters": int(np.unique(fit.labels).size),
    }
    if dataset.labels is None:
        return metrics

    truth = dataset.labels
    inliers = truth >= 0 # -1 for outliers, 0..k-1 for inliers
    k_true = len(dataset.means)
    metrics["inlier_sse_per_point"] = float(fit.squared_distances[inliers].mean())
    if indices is not None:
        selected = truth[list(indices)]
        metrics["outlier_seed_rate"] = float(np.mean(selected < 0))
        metrics["inlier_seed_coverage"] = np.unique(selected[selected >= 0]).size / k_true
        if dataset.rare_label is not None:
            metrics["rare_seeded"] = int(np.any(selected == dataset.rare_label))

    if len(fit.centers) == k_true:
        distances = cdist(dataset.means, fit.centers)
        rows, cols = linear_sum_assignment(distances)
        metrics["mean_centroid_error"] = float(distances[rows, cols].mean())
        metrics["inlier_ari"] = adjusted_rand_score(truth[inliers], fit.labels[inliers])
    if dataset.rare_label is not None:
        # Match the inlier partition by per-component F1. Every true component
        # has equal weight in this matching, including the rare one.
        counts = contingency_matrix(truth[inliers], fit.labels[inliers])
        denom = counts.sum(axis=1)[:, None] + counts.sum(axis=0)[None, :]
        f1 = 2 * counts / denom
        rows, cols = linear_sum_assignment(f1, maximize=True)
        rare_match = rows == dataset.rare_label
        metrics["rare_f1"] = float(f1[rows[rare_match], cols[rare_match]].sum())
    return metrics
