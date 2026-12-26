"""馬場ごとのペース分布と、ペース別の逃げ馬の成績を比較する。"""

import numpy as np
import pandas as pd

from eda_pace import load_starts
from keiba_ai.features.pace import COURSE

SURFACE = "芝・ダート区分"
GOING = "馬場状態1"


def summarize(races, leaders):
    # 出走頭数によって重みが変わらないよう、ペースの分母はレース数にする。
    counts = races.groupby([SURFACE, GOING, "ペース"], observed=True).size().unstack(fill_value=0)
    print(counts.assign(合計=counts.sum(axis=1)))
    print((100 * counts.div(counts.sum(axis=1), axis=0)).round(2))
    print(races.groupby([SURFACE, GOING], observed=True)["基準秒差"].mean().round(3))
    print(leaders.groupby([SURFACE, "ペース", GOING], observed=True)["3着以内"]
          .agg(["size", "sum", "mean"]).round(4))


def compare(group):
    """同場同日の相関を考慮した率差の近似区間と、条件をそろえた差。"""
    wet = group["道悪"]
    y = group["3着以内"].astype(float)
    rates = y.groupby(wet).mean()
    counts = wet.value_counts()
    if not {True, False}.issubset(counts.index):
        raise ValueError("良と道悪の両方が必要です")
    diff = rates[True] - rates[False]
    residual = (y - wet.map(rates)) * np.where(wet, 1, -1) / wet.map(counts)
    daily = residual.groupby([group["競馬場名"], group["レース日付"]]).sum()
    margin = 1.96 * np.sqrt((daily ** 2).sum())

    keys = [*COURSE, "頭数", "道悪"]
    table = group.groupby(keys, dropna=False, observed=True)["3着以内"]
    cells = table.agg(["mean", "size"]).unstack("道悪").dropna()
    weight = cells["size"].min(axis=1)
    gap = cells["mean"][True] - cells["mean"][False]
    matched = np.average(gap, weights=weight) if weight.sum() else np.nan
    return [counts[False], counts[True], rates[False], rates[True],
            diff, diff - margin, diff + margin, matched, weight.sum()]


def comparison_table(leaders):
    groups = leaders.groupby([SURFACE, "ペース"], observed=True)
    result = pd.DataFrame.from_dict({k: compare(g) for k, g in groups}, orient="index",
                                    columns=["良数", "道悪数", "良", "道悪", "差", "下限", "上限", "調整差", "重み"])
    result.loc[:, "良":"調整差"] *= 100
    return result.round(2)


def relative_pace(history, minimum=30):
    """良・道悪の両方で前年までの標本が足りるコースだけを比較する。"""
    keys = COURSE + ["道悪"]
    year = history["レース日付"].dt.year
    parts = []
    for current in sorted(year.unique())[1:]:
        past = history.loc[year < current].groupby(keys)["前半3F"]
        stats = past.agg(["count", "mean", "std"])
        stats = stats.loc[(stats["count"] >= minimum) & (stats["std"] > 0)]
        both = stats.groupby(level=COURSE)["count"].transform("size").eq(2)
        sample = history.loc[year == current].join(stats.loc[both], on=keys, how="inner")
        z = (sample["前半3F"] - sample["mean"]) / sample["std"]
        parts.append(pd.cut(z, [-np.inf, -.5, .5, np.inf], labels=["ハイ", "ミドル", "スロー"]))
    return pd.concat(parts)


def main():
    starts, pace, _ = load_starts()
    starts["頭数"] = starts.groupby("レースID")["馬番"].transform("size")
    valid = starts.dropna(subset=["ペース", GOING]).copy()
    valid["道悪"] = valid[GOING].ne("良")
    races = valid.drop_duplicates("レースID").set_index("レースID")
    delta = pace.set_index("レースID")
    races["基準秒差"] = delta["前半3F"] - delta["mean"]
    leaders = valid.loc[valid["位置"].eq("逃げ")]
    print("レース数、逃げ馬の延べ出走数", len(races), len(leaders))
    summarize(races, leaders)
    print(comparison_table(leaders).to_string())
    going = starts.drop_duplicates("レースID").set_index("レースID")[GOING]
    history = delta[COURSE + ["レース日付", "前半3F"]].join(going).dropna(subset=[GOING])
    history["道悪"] = history[GOING].ne("良")
    alternate = relative_pace(history)
    sample = leaders.loc[leaders["レースID"].isin(alternate.dropna().index)].copy()
    print("共通対象の従来基準")
    print(comparison_table(sample).to_string())
    sample["ペース"] = sample["レースID"].map(alternate)
    print("共通対象の良・道悪別基準")
    print(comparison_table(sample).to_string())


if __name__ == "__main__":
    main()
