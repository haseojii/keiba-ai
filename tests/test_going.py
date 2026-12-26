from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from eda_going import COURSE, compare, relative_pace


class GoingTest(unittest.TestCase):
    def test_prior_years_and_separate_conditions(self):
        df = pd.DataFrame([["東京", "芝", 1600, "左", "区分なし"]] * 6, columns=COURSE)
        df["レース日付"] = pd.to_datetime(["2016-01-01"] * 4 + ["2017-01-01"] * 2)
        df["道悪"] = [False, False, True, True, False, True]
        df["前半3F"] = [33, 35, 35, 37, 35, 35]
        self.assertEqual(relative_pace(df, minimum=2).tolist(), ["スロー", "ハイ"])
        self.assertTrue(relative_pace(df, minimum=3).empty)

    def test_unmatched_field_size_excluded_from_adjusted_gap(self):
        df = pd.DataFrame([["東京", "芝", 1600, "左", None]] * 3, columns=COURSE)
        df["レース日付"] = [1, 2, 3]
        df["道悪"] = [False, True, True]
        df["頭数"] = [12, 12, 18]
        df["3着以内"] = [False, True, False]
        result = compare(df)
        self.assertEqual(result[4], 0.5)
        self.assertEqual(result[7], 1)
