import pandas as pd


def meeting_week(starts: pd.DataFrame) -> pd.Series:
    """開催初日の週を1とする経過週。開催を丸ごと渡す。"""
    date = starts["レース日付"]
    monday = date - pd.to_timedelta(date.dt.weekday, unit="D")
    keys = [date.dt.year, starts["競馬場名"], starts["開催回数"]]
    first = monday.groupby(keys).transform("min")
    return (monday - first).dt.days // 7 + 1
