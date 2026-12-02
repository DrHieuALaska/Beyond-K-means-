from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Seeding:
    indices: tuple[int, ...]
    distance_evaluations: int


class Initializer(ABC):
    """Select distinct input row indices without modifying the input points."""

    def seed(self, points: np.ndarray, k: int, rng: np.random.Generator) -> Seeding:
        if not 1 <= k <= len(points):
            raise ValueError("k must be between 1 and the number of rows")
        return self._seed(points, k, rng)

    @abstractmethod
    def _seed(self, points: np.ndarray, k: int, rng: np.random.Generator) -> Seeding:
        """Return k distinct row indices and the number of distances computed."""
