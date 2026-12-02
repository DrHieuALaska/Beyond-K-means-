import numpy as np
from scipy.spatial.distance import cdist

from .base import Initializer, Seeding


class DistanceWeightedInitializer(Initializer):
    """Share nearest-distance updates across distance-weighted strategies."""

    def _weights(self, nearest):
        return nearest

    def _candidate_count(self, k):
        return 1

    def _seed(self, points, k, rng):
        first = int(rng.integers(len(points)))
        if k == 1:
            return Seeding((first,), 0)

        trials = self._candidate_count(k)
        indices = [first]
        used = np.zeros(len(points), dtype=bool)
        used[first] = True
        nearest = cdist(points, points[[first]], metric="sqeuclidean")[:, 0]
        evaluations = len(points)

        for step in range(1, k):
            weights = self._weights(nearest)
            weight_sum = weights.sum()
            if weight_sum == 0:
                candidates = rng.choice(np.flatnonzero(~used), size=trials)
            else:
                candidates = rng.choice(len(points), p=weights / weight_sum, size=trials)

            if trials == 1 and step == k - 1:
                indices.append(int(candidates[0]))
                break

            distances = cdist(points, points[candidates], metric="sqeuclidean")
            np.minimum(distances, nearest[:, None], out=distances)
            best = int(np.argmin(distances.sum(axis=0)))
            chosen = int(candidates[best])
            nearest = distances[:, best].copy()
            evaluations += len(points) * trials
            indices.append(chosen)
            used[chosen] = True
        return Seeding(tuple(indices), evaluations)
