"""馬場の欠測を良と区別し、過去走のペースだけを予測に渡す。"""

import pandas as pd

from .pace import COURSE

GOING = ["稍重", "重", "不良", "馬場不明"]
PREVIOUS = ["前走補正Z", "補正不能"]
INTERACTIONS = ["道悪逃げ", "道悪先団"]


def adjusted_z(races, minimum=30):
    """同コース・同馬場群（良／道悪）の前年までの時計を基準にする。"""
    keys = COURSE + ["道悪"]
    year = races["レース日付"].dt.year
    z = pd.Series(float("nan"), index=races.index)
    for current in sorted(year.unique())[1:]:
        past = races.loc[year < current].groupby(keys)["前半3F"]
        stats = past.agg(["count", "mean", "std"])
        valid = stats["count"].ge(minimum) & stats["std"].gt(0)
        sample = races.loc[year == current].join(stats.loc[valid], on=keys)
        z.loc[sample.index] = (sample["前半3F"] - sample["mean"]) / sample["std"]
    return z


def add_going(df, pace):
    df = df.sort_values("レース日付").copy()
    condition = df["馬場状態1"]
    if (~condition.dropna().isin(["良", "稍重", "重", "不良"])).any():
        raise ValueError("想定外の馬場状態です")
    for name in GOING:
        df[name] = condition.fillna("馬場不明").eq(name).astype(int)
    wet = condition.isin(["稍重", "重", "不良"])
    df["道悪逃げ"] = wet * df["前走逃げ"]
    df["道悪先団"] = wet * df["前走先団"]
    races = pace.set_index("レースID")[COURSE + ["レース日付", "前半3F"]].copy()
    going = pd.Series(wet.astype("Int64").where(condition.notna()).values, index=df["レースID"])
    races["道悪"] = going.groupby(level=0).first()
    current = df["レースID"].map(adjusted_z(races))
    previous = current.groupby([df["馬名"], df["推定生年"]]).shift()
    df["補正不能"] = previous.isna().astype(int)
    df["前走補正Z"] = previous.fillna(0)
    return df
