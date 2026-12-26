from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from keiba_ai.features.track_bias import outside_record, prior_record


def main():
    raw = ROOT / "data/raw"
    keys = ["レース日付", "競馬場名", "芝・ダート区分", "発走時刻"]
    cols = ["レースID", "障害区分", "馬番", "着順", "着順注記", *keys]
    rows = pd.read_csv(raw / "19860105-20210731_race_result.csv", usecols=cols, dtype=str)
    rows = rows.loc[rows["レース日付"].str[:4].between("2016", "2019") & rows["障害区分"].isna()].copy()
    times = rows["発走時刻"].str.replace(r":00$", "", regex=True).where(
        rows["発走時刻"].str.count(":").eq(2), rows["発走時刻"])
    rows["発走時刻"] = pd.to_datetime(times, format="%H:%M")
    races = rows[["レースID", *keys]].drop_duplicates().set_index("レースID")
    corner = pd.read_csv(raw / "20020615-20210731_corner_passing_order.csv",
                         usecols=["レースID", "4コーナー"], dtype=str).set_index("レースID")
    rows["着順"] = pd.to_numeric(rows["着順"], errors="coerce")
    valid = rows["着順"].gt(0) & ~rows["着順注記"].isin(["取", "除", "中", "失"])
    ranks = {rid: dict(zip(group["馬番"].astype(int), group["着順"]))
             for rid, group in rows.loc[valid].groupby("レースID")}
    records = [outside_record(order, ranks.get(rid, {}))
               for rid, order in corner["4コーナー"].reindex(races.index).fillna("").items()]
    races[["外先着", "組数"]] = records
    df = prior_record(races)
    print("対象・比較可能", len(df), df["組数"].gt(0).sum())
    print(df.groupby("芝・ダート区分")[["外先着", "組数"]].sum())
    # 仮の区切りで、傾向がその後も続くかを見る。
    df = df.loc[df["既走組数"].ge(5) & df["組数"].gt(0)].copy()
    df["事前区分"] = pd.cut(df["既走外先着率"], [-1, .4, .6, 1],
                            labels=["40%以下", "40%超60%以下", "60%超"])
    table = df.groupby(["芝・ダート区分", "事前区分"], observed=True).agg(
        レース数=("組数", "size"), 外先着=("外先着", "sum"), 組数=("組数", "sum"))
    table["今回外先着率"] = table["外先着"] / table["組数"]
    print(table.to_string())


if __name__ == "__main__":
    main()
