import unittest

import pandas as pd

from src.keiba_ai.features.track_bias import outside_record, prior_record


class TrackBiasTest(unittest.TestCase):
    def test_relative_position_only(self):
        order = "(*12,3,1)9(2,5)(4,6)"
        ranks = {12: 3, 3: 1, 1: 2, 2: 4, 5: 4, 4: 6}
        self.assertEqual(outside_record(order, ranks), (1, 1))

    def test_prior_only(self):
        races = pd.DataFrame({
            "レース日付": [1, 1, 1, 1, 2], "競馬場名": ["東京"] * 5,
            "芝・ダート区分": ["芝", "芝", "芝", "ダート", "芝"],
            "発走時刻": [12, 10, 12, 11, 13], "外先着": [2, 1, 2, 2, 2],
            "組数": [2] * 5,
        })
        result = prior_record(races)
        self.assertEqual(result["既走組数"].tolist(), [2, 0, 2, 0, 0])
        self.assertEqual(result.loc[0, "既走外先着率"], 0.5)
