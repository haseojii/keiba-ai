import unittest

import pandas as pd

from src.keiba_ai.features.previous_finish import previous_finish_table


class PreviousFinishTest(unittest.TestCase):
    def test_history(self):
        rows = pd.DataFrame([
            [3, "2017-01-03", 1, "ア", 4, None, 4, None, 36],
            [1, "2016-12-01", 1, "ア", 3, None, 1, None, 34],
            [1, "2016-12-01", 2, "イ", 3, None, 2, None, 34],
            [2, "2016-12-20", 1, "ア", 3, None, None, "取", None],
            [3, "2017-01-03", 2, "イ", 4, None, None, "中", None],
            [4, "2017-01-20", 2, "イ", 4, None, 3, None, 35],
        ], columns=["レースID", "レース日付", "馬番", "馬名", "馬齢", "障害区分", "着順", "着順注記", "上り"])
        rows["レース日付"] = pd.to_datetime(rows["レース日付"])
        result = previous_finish_table(rows)
        self.assertEqual(len(result), 5)
        self.assertEqual(result.loc[0, "前走上がり"], "最速")
        self.assertEqual(result.loc[0, "前走着順"], 1)
        self.assertTrue(pd.isna(result.loc[5, "前走着順"]))
        self.assertEqual(result.loc[4, "前走上がり"], "最速")
        self.assertFalse(result.loc[4, "3着以内"])
        self.assertEqual(result.loc[5, "前走上がり"], "不明")
        self.assertEqual(result.loc[1, "前走上がり"], "不明")
