import unittest

import numpy as np

from kmeans_bench.initialization.sampling import seed_centers
from kmeans_bench.optimization.lloyd import assign, lloyd


class AlgorithmTests(unittest.TestCase):
    def test_methods_share_first_center_and_count_work(self):
        points = np.arange(30, dtype=float).reshape(15, 2)
        seeds = [seed_centers(points, 4, np.random.default_rng(5), method, local_trials=3)
                 for method in ("uniform", "kmeans_pp", "capped_pp", "greedy_pp")]
        self.assertEqual(len({seed.indices[0] for seed in seeds}), 1)
        self.assertEqual([seed.distance_evaluations for seed in seeds], [0, 45, 45, 150])
        self.assertTrue(all(len(set(seed.indices)) == 4 for seed in seeds))

    def test_duplicate_coordinates_fall_back_to_available_rows(self):
        points = np.zeros((4, 2))
        for method in ("uniform", "kmeans_pp", "capped_pp", "greedy_pp"):
            seed = seed_centers(points, 4, np.random.default_rng(5), method)
            self.assertEqual(set(seed.indices), set(range(4)))

    def test_lloyd_preserves_center_count_and_returns_nearest_assignments(self):
        points = np.array([[0.0], [1.0], [8.0], [9.0]])
        starting_centers = np.array([[0.0], [0.0], [8.0]])
        fit = lloyd(points, starting_centers, 20)
        self.assertTrue(fit.converged)
        self.assertEqual(fit.centers.shape, starting_centers.shape)
        self.assertEqual(fit.distance_evaluations, (fit.iterations + 1) * 4 * 3)
        labels, distances = assign(points, fit.centers)
        np.testing.assert_array_equal(fit.labels, labels)
        np.testing.assert_array_equal(fit.squared_distances, distances)
        self.assertLessEqual(distances.sum(), assign(points, starting_centers)[1].sum())
