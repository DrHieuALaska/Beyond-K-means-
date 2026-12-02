from math import isfinite

import numpy as np

from .distance_weighted import DistanceWeightedInitializer


class CappedPlusPlusInitializer(DistanceWeightedInitializer):
    """Cap D² sampling weights relative to the median positive distance squared."""

    def __init__(self, cap_factor=4.0):
        if type(cap_factor) not in (int, float) or not isfinite(cap_factor) or cap_factor <= 0:
            raise ValueError("cap_factor must be positive and finite")
        self.cap_factor = cap_factor

    def _weights(self, nearest):
        positive = nearest[nearest > 0]
        if len(positive):
            return np.minimum(nearest, self.cap_factor * np.median(positive))
        return nearest
