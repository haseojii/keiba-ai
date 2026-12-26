import unittest

import pandas as pd

from src.keiba_ai.features.going import add_going, adjusted_z
from src.keiba_ai.features.pace import COURSE


class GoingFeaturesTest(unittest.TestCase):
    def setUp(self):
        races = pd.DataFrame([["東京", "芝", 1600, "左", "区分なし"]] * 32, columns=COURSE)
        races["レースID"] = range(32)
        races["レース日付"] = pd.date_range("2018-01-01", periods=32)
        races.loc[30:, "レース日付"] = pd.to_datetime(["2019-01-01", "2019-01-02"])
        races["前半3F"] = [34, 36] * 15 + [37, 31]
        self.races = races

    def test_minimum_is_per_going(self):
        races = self.races.assign(道悪=0)
        races.loc[31, "道悪"] = 1
        z = adjusted_z(races)
        self.assertGreater(z.loc[30], 0)
        self.assertTrue(pd.isna(z.loc[31]))

    def test_current_time_never_used(self):
        df = self.races.assign(馬名="仮", 推定生年=2015, 馬場状態1="良", 前走逃げ=1, 前走先団=0)
        df.loc[31, "馬場状態1"] = None
        result = add_going(df.iloc[::-1], self.races)
        self.assertEqual(result.loc[30, "補正不能"], 1)
        self.assertEqual(result.loc[30, "前走補正Z"], 0)
        self.assertGreater(result.loc[31, "前走補正Z"], 0)
        self.assertEqual(result.loc[31, "馬場不明"], 1)
