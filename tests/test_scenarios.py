import unittest

import numpy as np
import pandas as pd

from src.keiba_ai.models.allocation import allocate
from src.keiba_ai.models.pace_scenarios import balance, PACES


class ScenarioTest(unittest.TestCase):
    def test_race_totals(self):
        raw = np.random.default_rng(0).dirichlet([1, 2, 5], 18)
        result = balance(raw, [1] * 8 + [2] * 10)
        np.testing.assert_allclose(result.sum(axis=1), 1)
        for race in [result[:8], result[8:]]:
            np.testing.assert_allclose(race.sum(axis=0)[:2], [1, 2])

    def test_hedge(self):
        race = pd.DataFrame({"レースID": ["r", "r"], "馬番": ["1", "2"]})
        for p, w, chance in zip(PACES, [.72, .18, .10], [.8, .5, .2]):
            race[p + "確率"] = w
            race[p + "3着以内"] = [chance, .9]
            race[p + "勝率"] = [.1, (1 - chance) / 2]
        offers = {("1", "複勝"): 2, ("2", "単勝"): 4}
        bets, _, expected = allocate(race, offers, 1000)
        self.assertEqual(list(bets.values()), [1000, 0])
        self.assertAlmostEqual(expected, 1372)
        bets, payouts, _ = allocate(race, offers, 1000, .5)
        self.assertEqual(list(bets.values()), [500, 500])
        np.testing.assert_allclose(list(payouts.values()), 1000)
        with self.assertRaises(ValueError):
            allocate(race, offers, 1050)
