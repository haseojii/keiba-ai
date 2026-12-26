import unittest

import pandas as pd

from src.keiba_ai.features.pace import COURSE, pace_table, running_style


class PaceTest(unittest.TestCase):
    def test_position(self):
        result = running_style(pd.Series([1, 4, 5, None]), pd.Series([12] * 4))
        self.assertEqual(result.iloc[:3].tolist(), ["逃げ", "先団", "差し"])
        self.assertTrue(pd.isna(result.iloc[3]))

    def test_prior_years_only(self):
        races = pd.DataFrame([["東京", "芝", 1600, "左", None]] * 5, columns=COURSE)
        races["レースID"] = range(5)
        races["レース日付"] = pd.to_datetime(["2016-01-01"] * 2 + ["2017-01-01"] * 3)
        races.loc[4, "競馬場名"] = "中山"
        laps = pd.DataFrame({"レースID": range(5), "ラップタイム1": [11, 13, 11, 13, 12],
                             "ラップタイム2": 12, "ラップタイム3": 12})
        result = pace_table(races, laps, minimum=2)
        self.assertEqual(result["ペース"].dropna().tolist(), ["ハイ", "スロー"])
        self.assertEqual(result.loc[2, "mean"], 36)
