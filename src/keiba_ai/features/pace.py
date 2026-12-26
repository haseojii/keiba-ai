"""過去の同条件に対する前半の速さと、3角の位置取り。"""

import pandas as pd


COURSE = ["競馬場名", "芝・ダート区分", "距離(m)", "右左回り・直線区分", "内・外・襷区分"]


def running_style(position: pd.Series, size: pd.Series) -> pd.Series:
    style = pd.Series("差し", index=position.index, dtype="string")
    style[position <= size / 3] = "先団"
    style[position == 1] = "逃げ"
    return style.where(position.between(1, size))


def pace_table(races: pd.DataFrame, laps: pd.DataFrame, minimum: int = 30) -> pd.DataFrame:
    """各年の開始前に基準を固定。先頭区間が100mの距離は対象外。"""
    races = races.merge(laps, on="レースID", validate="one_to_one")
    races["内・外・襷区分"] = races["内・外・襷区分"].astype("string").fillna("区分なし")
    distance = pd.to_numeric(races["距離(m)"])
    splits = races[[f"ラップタイム{i}" for i in range(1, 4)]].apply(pd.to_numeric)
    valid = distance.ge(1200) & distance.mod(200).eq(0) & splits.gt(0).all(axis=1)
    races["前半3F"] = splits.sum(axis=1).round(1).where(valid)
    year = races["レース日付"].dt.year
    parts = []
    for current in sorted(year.unique()):
        past = races.loc[year < current].groupby(COURSE, dropna=False)["前半3F"]
        stats = past.agg(["count", "mean", "std"])
        part = races.loc[year == current].join(stats, on=COURSE)
        enough = (part["count"] >= minimum) & (part["std"] > 0)
        z = (part["前半3F"] - part["mean"]) / part["std"].where(enough)
        part["ペース"] = pd.cut(z, [-float("inf"), -0.5, 0.5, float("inf")],
                                labels=["ハイ", "ミドル", "スロー"])
        parts.append(part)
    return pd.concat(parts)
