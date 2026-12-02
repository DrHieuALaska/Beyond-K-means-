from dataclasses import dataclass

import numpy as np
from scipy.spatial.distance import cdist


@dataclass(frozen=True)
class Fit:
    centers: np.ndarray
    labels: np.ndarray
    squared_distances: np.ndarray
    iterations: int
    distance_evaluations: int
    converged: bool


def assign(points, centers):
    distances = cdist(points, centers, metric="sqeuclidean")
    labels = distances.argmin(axis=1)
    return labels, distances[np.arange(len(points)), labels]


def lloyd(points, initial_centers, max_iter):
    """Update until memberships stabilize. Keep the last center of empty clusters."""
    centers = initial_centers.copy()
    k = len(centers)
    labels, residuals = assign(points, centers)
    converged = False
    for iteration in range(1, max_iter + 1):
        counts = np.bincount(labels, minlength=k)
        sums = np.zeros_like(centers)
        np.add.at(sums, labels, points)
        np.divide(sums, counts[:, None], out=centers, where=counts[:, None] > 0)
        previous = labels
        labels, residuals = assign(points, centers)
        if np.array_equal(previous, labels):
            converged = True
            break
    return Fit(centers, labels, residuals, iteration, (iteration + 1) * len(points) * k, converged)
