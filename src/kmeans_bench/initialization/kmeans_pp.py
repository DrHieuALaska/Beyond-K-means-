from .distance_weighted import DistanceWeightedInitializer


class KMeansPlusPlusInitializer(DistanceWeightedInitializer):
    """Select one candidate per step with probability proportional to D²."""
