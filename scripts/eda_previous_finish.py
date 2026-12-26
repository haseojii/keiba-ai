from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from keiba_ai.features.previous_finish import previous_finish_table


def main() -> None:
    path = ROOT / "data/raw/19860105-20210731_race_result.csv"
    columns = ["レースID", "レース日付", "馬番", "馬名", "馬齢", "障害区分", "着順", "着順注記", "上り"]
    rows = pd.read_csv(path, usecols=columns, dtype=str)
    rows["レース日付"] = pd.to_datetime(rows["レース日付"])
    period = rows.loc[rows["レース日付"].dt.year.between(2016, 2019)]
    print(period["着順注記"].fillna("注記なし").value_counts())
    starts = previous_finish_table(period)
    print("平地出走数", len(starts), "上がり不明", starts["上がり区分"].isna().sum())
    print("全体の3着以内率", format(starts["3着以内"].mean(), ".2%"))
    summary = starts.groupby("前走上がり")["3着以内"].agg(["size", "sum", "mean"])
    summary.columns = ["出走数", "3着以内数", "3着以内率"]
    print(summary.to_string(formatters={"3着以内率": "{:.2%}".format}))

    previous = pd.cut(
        starts["前走着順"], [0, 1, 3, 5, 9, float("inf")],
        labels=["1着", "2〜3着", "4〜5着", "6〜9着", "10着以下"],
    )
    known = starts["前走上がり"].ne("不明")
    groups = starts.loc[known].groupby([previous, "前走上がり"], observed=True)
    print(groups["3着以内"].agg(["size", "sum", "mean"]).to_string(
        formatters={"mean": "{:.2%}".format}
    ))


if __name__ == "__main__":
    main()
