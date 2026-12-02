import numpy as np

from .distance_weighted import DistanceWeightedInitializer


class GreedyPlusPlusInitializer(DistanceWeightedInitializer):
    """Draw several D² candidates and choose the one with the lowest potential."""

    def __init__(self, local_trials=None):
        if local_trials is not None and (type(local_trials) is not int or local_trials < 1):
            raise ValueError("local_trials must be a positive integer")
        self.local_trials = local_trials

    def _candidate_count(self, k):
        return self.local_trials if self.local_trials is not None else 2 + int(np.log(k))
