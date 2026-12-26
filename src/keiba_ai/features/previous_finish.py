import pandas as pd


def previous_finish_table(rows: pd.DataFrame) -> pd.DataFrame:
    """平地の出走ごとに、対象期間内の直近平地出走の上がり区分を付ける。"""
    note = rows["着順注記"]
    df = rows.loc[rows["障害区分"].isna() & ~note.isin(["取", "除"])].copy()
    if df.duplicated(["レースID", "馬番"]).any():
        raise ValueError("レースIDと馬番が重複しています")
    position = pd.to_numeric(df["着順"], errors="coerce")
    unfinished = df["着順注記"].isin(["中", "失"])
    if (~unfinished & ~position.gt(0)).any():
        raise ValueError("着順が不明な出走があります")
    df["3着以内"] = position.between(1, 3) & ~unfinished

    seconds = pd.to_numeric(df["上り"], errors="coerce")
    seconds = seconds.where(seconds.gt(0) & ~unfinished)
    rank = seconds.groupby(df["レースID"]).rank(method="min")
    df["上がり区分"] = rank.map(lambda r: "最速" if r == 1 else "その他", na_action="ignore")

    # 固有IDがないため、馬名と推定生年で仮に照合する。
    df["推定生年"] = df["レース日付"].dt.year - pd.to_numeric(df["馬齢"])
    keys = ["馬名", "推定生年"]
    if df.duplicated(keys + ["レース日付"]).any():
        raise ValueError("同一馬候補が同日に複数回出走しています")
    df = df.sort_values("レース日付")
    df["前走着順"] = pd.to_numeric(df.groupby(keys)["着順"].shift(1), errors="coerce")
    df["前走上がり"] = df.groupby(keys)["上がり区分"].shift(1).fillna("不明")
    return df
