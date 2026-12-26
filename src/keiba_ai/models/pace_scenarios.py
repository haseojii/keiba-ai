"""展開の確率と、展開ごとの着順確率を別々に推定する。"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PACES = ["ハイ", "ミドル", "スロー"]
RACE = ["頭数", "距離", "芝", "前走逃げ数", "前走先団数", "位置不明数"]
HORSE = ["距離", "芝", "馬番比", "前走順位比", "履歴なし", "前走最速",
         "前走逃げ", "前走先団", "位置不明"]


def features(starts):
    """日付順の平地出走から、直前の出走までに分かる情報を作る。"""
    df = starts.sort_values("レース日付").copy()
    df["頭数"] = df.groupby("レースID")["馬番"].transform("size")
    df["距離"] = pd.to_numeric(df["距離(m)"])
    df["芝"] = df["芝・ダート区分"].eq("芝").astype(int)
    df["馬番比"] = pd.to_numeric(df["馬番"]) / df["頭数"]
    history = df.groupby(["馬名", "推定生年"])
    last = history["位置"].shift()
    df["前走順位比"] = (df["前走着順"] / history["頭数"].shift()).fillna(0.5)
    df["履歴なし"] = df["前走着順"].isna().astype(int)
    df["前走最速"] = df["前走上がり"].eq("最速").astype(int)
    df["前走逃げ"] = last.eq("逃げ").fillna(False).astype(int)
    df["前走先団"] = last.eq("先団").fillna(False).astype(int)
    df["位置不明"] = last.isna().astype(int)
    for column in ["前走逃げ", "前走先団", "位置不明"]:
        df[column + "数"] = df.groupby("レースID")[column].transform("sum")
    return df


def balance(probabilities, race_ids):
    """同着なしを仮定し、各馬の合計を1、各レースの1着枠を1、2〜3着枠を2に合わせる。"""
    groups, _ = pd.factorize(np.asarray(race_ids))
    size = np.bincount(groups)
    if (size < 4).any():
        raise ValueError("4頭以上のレースが必要です")
    targets = np.column_stack([np.ones(len(size)), np.full(len(size), 2), size - 3])
    prob = probabilities.copy()
    for _ in range(100):
        totals = np.column_stack([np.bincount(groups, weights=p) for p in prob.T])
        if np.allclose(totals, targets, rtol=1e-8):
            return prob
        prob *= (targets / totals)[groups]
        prob /= prob.sum(axis=1, keepdims=True)
    raise ValueError("着順確率の補正が収束しませんでした")


def classifier():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))


def predict(train, entries, *, race_columns=RACE, horse_columns=HORSE):
    """学習用の実測ペースは教師データにだけ使い、予測時には全展開を計算する。"""
    races = train.drop_duplicates("レースID")
    model = classifier().fit(races[race_columns], races["ペース"])
    weights = pd.DataFrame(model.predict_proba(entries[race_columns]), index=entries.index,
                           columns=model.classes_)[PACES]
    result = entries[["レースID", "馬番", "馬名"]].copy()
    for pace in PACES + ["共通"]:
        sample = train if pace == "共通" else train.loc[train["ペース"].eq(pace)]
        win = pd.to_numeric(sample["着順"], errors="coerce").eq(1) & sample["3着以内"]
        target = np.select([win, sample["3着以内"]], [0, 1], default=2)
        model = classifier().fit(sample[horse_columns], target)
        raw = model.predict_proba(entries[horse_columns])
        probs = balance(raw, entries["レースID"])
        result[pace + "勝率"] = probs[:, 0]
        result[pace + "3着以内"] = probs[:, :2].sum(axis=1)
    for pace in PACES:
        result[pace + "確率"] = weights[pace]
    for outcome in ["勝率", "3着以内"]:
        result["総合" + outcome] = sum(weights[p] * result[p + outcome] for p in PACES)
    return result
