import unittest

import pandas as pd

from src.keiba_ai.features.meeting import meeting_week


class MeetingWeekTest(unittest.TestCase):
    def test_calendar_gap_and_reset(self):
        starts = pd.DataFrame({
            "レース日付": pd.to_datetime(["2019-01-19", "2019-01-05", "2019-01-06",
                                      "2019-01-19", "2019-01-26", "2020-01-05"]),
            "競馬場名": ["東京", "東京", "東京", "京都", "東京", "東京"],
            "開催回数": [1, 1, 1, 1, 2, 1],
        })
        self.assertEqual(meeting_week(starts).tolist(), [3, 1, 1, 1, 1, 1])
