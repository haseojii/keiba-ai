from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from keiba_ai.features.pace import COURSE, pace_table, running_style
from keiba_ai.features.previous_finish import previous_finish_table


def report(df, keys):
    summary = df.groupby(keys, observed=True)["3着以内"].agg(["size", "sum", "mean"])
    print(summary.to_string(formatters={"mean": "{:.2%}".format}))


def load_starts():
    raw = ROOT / "data/raw"
    columns = ["レースID", "レース日付", "馬番", "馬名", "馬齢", "障害区分",
               "着順", "着順注記", "上り", "3コーナー", "開催回数", "馬場状態1", *COURSE]
    rows = pd.read_csv(raw / "19860105-20210731_race_result.csv", dtype=str, usecols=columns)
    rows["レース日付"] = pd.to_datetime(rows["レース日付"])
    starts = previous_finish_table(rows.loc[rows["レース日付"].dt.year.between(2016, 2019)])
    laps = pd.read_csv(raw / "19860105-20210731_laptime.csv", dtype=str, usecols=range(4))
    races = starts[["レースID", "レース日付", *COURSE]].drop_duplicates()
    pace = pace_table(races, laps)
    starts["ペース"] = starts["レースID"].map(pace.set_index("レースID")["ペース"])
    size = starts.groupby("レースID")["馬番"].transform("size")
    starts["位置"] = running_style(pd.to_numeric(starts["3コーナー"]), size)
    return starts, pace, len(races)


def main():
    starts, pace, count = load_starts()
    print("判定可能レース", pace["ペース"].count(), "/", count)
    print(pace.loc[pace["レース日付"].dt.year.eq(2019) & pace["ペース"].notna()]
          .drop_duplicates(COURSE).nlargest(8, "count")[COURSE + ["count", "mean", "std"]])
    print("当該レースの3着以内率")
    report(starts, ["位置", "ペース"])
    print("ダート1800mの逃げ・同レース3着以内率")
    selected = starts["位置"].eq("逃げ") & starts["距離(m)"].eq("1800")
    report(starts.loc[selected & starts["芝・ダート区分"].eq("ダート")], ["競馬場名", "ペース"])
    # 判定不能な出走も残したまま直前の平地レースを参照する。
    history = starts.groupby(["馬名", "推定生年"])
    starts["前走位置"] = history["位置"].shift()
    starts["前走ペース"] = history["ペース"].shift()
    print("前走10着以下の次走3着以内率")
    report(starts.loc[starts["前走着順"] >= 10], ["前走位置", "前走ペース"])


if __name__ == "__main__":
    main()
