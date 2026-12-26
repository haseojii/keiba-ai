"""同一の出走に対する確率予測を段階的に比較する。"""

import pandas as pd

from eda_pace import load_starts
from keiba_ai.features.going import GOING, INTERACTIONS, PREVIOUS, add_going
from keiba_ai.models.pace_scenarios import HORSE, PACES, RACE, features, predict


def evaluate(result, test):
    win = pd.to_numeric(test["着順"], errors="coerce").eq(1) & test["3着以内"]
    first = ~test["レースID"].duplicated()
    pace_error = sum((result[p + "確率"] - test["ペース"].eq(p)) ** 2 for p in PACES)
    return {
        "展開": pace_error[first].mean(),
        "勝率": ((result["総合勝率"] - win) ** 2).mean(),
        "3着以内": ((result["総合3着以内"] - test["3着以内"]) ** 2).mean(),
    }


def main():
    starts, pace, _ = load_starts()
    df = add_going(features(starts), pace)
    df["期間内前走なし"] = df.groupby(["馬名", "推定生年"]).cumcount().eq(0)
    print("全出走", len(df), "ペース不明", df["ペース"].isna().sum())
    df = df.loc[df["ペース"].notna() & df["頭数"].ge(8)]
    train = df.loc[df["レース日付"].dt.year.lt(2019)]
    test = df.loc[df["レース日付"].dt.year.eq(2019)]
    for name, sample in [("学習", train), ("評価", test)]:
        print(name, sample["レースID"].nunique(), "戦", len(sample), "出走")
        print(sample[["履歴なし", "位置不明", "馬場不明", "補正不能"]].sum())
        print("前走上がり不明", sample["前走上がり"].eq("不明").sum())
        print("期間内前走なし", sample["期間内前走なし"].sum())
        print("履歴あり着順不明", (sample["前走着順"].isna() & ~sample["期間内前走なし"]).sum())
    versions = {
        "V1": (RACE, HORSE),
        "V2": (RACE + GOING, HORSE + GOING),
        "欠損フラグのみ": (RACE + GOING, HORSE + GOING + ["補正不能"]),
        "V3": (RACE + GOING, HORSE + GOING + PREVIOUS),
        "V4": (RACE + GOING, HORSE + GOING + PREVIOUS + INTERACTIONS),
    }
    scores = {}
    errors = {}
    for version, (race, horse) in versions.items():
        if df[race + horse].isna().any().any():
            raise ValueError("予測特徴量に未処理の欠損があります")
        entries = test[["レースID", "馬番", "馬名", *dict.fromkeys(race + horse)]]
        prediction = predict(train, entries, race_columns=race, horse_columns=horse)
        scores[version] = evaluate(prediction, test)
        errors[version] = (prediction["総合3着以内"] - test["3着以内"]) ** 2
    print(pd.DataFrame(scores).T.to_string(float_format="{:.9f}".format))
    # 同じ日の出走同士は独立とせず、日付単位で誤差差をまとめる。
    diff = errors["V4"] - errors["V1"]
    daily = (diff - diff.mean()).groupby(test["レース日付"]).sum()
    margin = 1.96 * (daily ** 2).sum() ** 0.5 / len(diff)
    print("3着以内 V4−V1 日付単位の近似95%区間", diff.mean() - margin, diff.mean() + margin)


if __name__ == "__main__":
    main()
