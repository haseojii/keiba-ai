"""2019年の過去レースを発走前に戻した想定で比較する。"""

import argparse
import pandas as pd
from eda_pace import load_starts
from keiba_ai.models.allocation import allocate
from keiba_ai.models.pace_scenarios import PACES, features, predict


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--race-id")
    parser.add_argument("--output", help="全予測の保存先CSV")
    parser.add_argument("--budget", type=int, help="仮想予算（100円単位）")
    parser.add_argument("--offers", help="候補CSV（馬番,券種,推定倍率）")
    parser.add_argument("--caution", type=float, default=0.25)
    args = parser.parse_args()
    if args.offers and (not args.race_id or args.budget is None):
        parser.error("候補には --race-id と --budget が必要です")
    if not args.offers and args.budget is not None:
        parser.error("予算には --offers が必要です")
    starts, _, _ = load_starts()
    df = features(starts)
    df = df.loc[df["ペース"].notna() & df["頭数"].ge(8)]
    train = df.loc[df["レース日付"].dt.year < 2019]
    test = df.loc[df["レース日付"].dt.year == 2019]
    result = predict(train, test)
    print("学習・評価レース数", train["レースID"].nunique(), test["レースID"].nunique())
    actual = pd.to_numeric(test["着順"], errors="coerce").eq(1) & test["3着以内"]
    for name, target in [("勝率", actual), ("3着以内", test["3着以内"])]:
        for method in ["共通", "総合"]:
            print(name, method, "Brier", round(((result[method + name] - target) ** 2).mean(), 6))
    race_id = args.race_id or result["レースID"].min()
    race = result.loc[result["レースID"].eq(race_id)]
    if race.empty:
        parser.error("対象の2019年レースが見つかりません")
    print("レースID", race_id)
    for p in PACES:
        print(p, format(race[p + "確率"].iloc[0], ".1%"))
    columns = [p + k for p in PACES + ["総合"] for k in ["勝率", "3着以内"]]
    print(race.sort_values("総合勝率", ascending=False)[["馬番", "馬名", *columns]]
          .to_string(index=False, float_format="{:.1%}".format))
    if args.output:
        result.to_csv(args.output, index=False, encoding="utf-8-sig")
    if args.offers:
        prices = pd.read_csv(args.offers, dtype={"馬番": str}).set_index(["馬番", "券種"])
        if not prices.index.is_unique:
            parser.error("馬番と券種が重複しています")
        offers = prices["推定倍率"].to_dict()
        for caution in [0, args.caution]:
            bets, payouts, average = allocate(race, offers, args.budget, caution)
            print("慎重度", caution, "仮想配分（円）", bets)
            print("展開別期待払戻（円）", {k: round(v) for k, v in payouts.items()},
                  "全体", round(average))
            if average <= args.budget:
                print("見送り可なら見送り（この配分の期待払戻が予算以下）")


if __name__ == "__main__":
    main()
