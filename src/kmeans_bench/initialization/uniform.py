from .base import Initializer, Seeding


class UniformInitializer(Initializer):
    """Sample rows uniformly without replacement."""

    def _seed(self, points, k, rng):
        first = int(rng.integers(len(points)))
        if k == 1:
            return Seeding((first,), 0)
        remaining = rng.choice(len(points) - 1, k - 1, replace=False)
        indices = remaining + (remaining >= first)
        return Seeding((first, *map(int, indices)), 0)
