"""当該レースの3角位置別の3着以内率を比較する。"""

from eda_pace import load_starts
from keiba_ai.features.meeting import meeting_week
from keiba_ai.features.pace import COURSE


def report(df, conditions):
    groups = df.groupby(conditions + ["位置"], observed=True)["3着以内"]
    table = groups.agg(["size", "mean"]).unstack()
    print(table.to_string(float_format="{:.2%}".format))


def matched_difference(df, variable, other):
    """両群に存在する同コース・同頭数の層を比較。小さい側の件数で重み付け。"""
    keys = COURSE + ["頭数", "位置", other, variable]
    groups = df.groupby(keys, dropna=False, observed=True)["3着以内"]
    table = groups.agg(["size", "mean"]).unstack(variable).dropna()
    weight = table["size"].min(axis=1)
    difference = table["mean"][True] - table["mean"][False]
    by = ["芝・ダート区分", "位置"]
    counts = weight.groupby(level=by).sum()
    delta = (difference * weight).groupby(level=by).sum() / counts
    return (100 * delta).round(2).to_frame("差").assign(重み合計=counts)


def main():
    starts, _, _ = load_starts()
    starts["週"] = meeting_week(starts)
    starts["頭数"] = starts.groupby("レースID")["馬番"].transform("size")
    df = starts.dropna(subset=["位置", "馬場状態1"]).copy()
    df["3週目以降"] = df["週"].ge(3)
    df["道悪"] = df["馬場状態1"].ne("良")
    for surface, group in df.groupby("芝・ダート区分"):
        print(surface, len(group), group["レースID"].nunique())
        report(group, ["週"])
        report(group, ["馬場状態1"])
        report(group, ["3週目以降", "道悪"])
    for variable, other in [("3週目以降", "馬場状態1"), ("道悪", "週")]:
        print(variable, "の有無による差（ポイント）")
        result = matched_difference(df, variable, other)
        for year, sample in df.groupby(df["レース日付"].dt.year):
            result[year] = matched_difference(sample, variable, other)["差"]
        print(result)


if __name__ == "__main__":
    main()
