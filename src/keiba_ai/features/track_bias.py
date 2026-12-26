"""4角の併走集団の両端を比較する。直線の走行レーンは不明。"""

import re

import pandas as pd


def outside_record(order, placings):
    wins = pairs = 0
    for group in re.findall(r"[(]([^()]*)[)]", order):
        numbers = re.findall(r"[0-9]+", group)
        if len(numbers) < 2:
            continue
        inner = placings.get(int(numbers[0]))
        outer = placings.get(int(numbers[-1]))
        if inner is None or outer is None or inner == outer:
            continue
        pairs += 1
        wins += int(outer < inner)
    return wins, pairs


def prior_record(races):
    """同日・同場・同一馬場種別の、発走時刻が早いレースだけを累積する。"""
    keys = ["レース日付", "競馬場名", "芝・ダート区分"]
    time_keys = keys + ["発走時刻"]
    cols = ["外先着", "組数"]
    totals = races.groupby(time_keys)[cols].sum().sort_index()
    prior = totals.groupby(level=keys).cumsum() - totals
    result = races.join(prior.add_prefix("既走"), on=time_keys)
    result["既走外先着率"] = result["既走外先着"] / result["既走組数"].replace(0, float("nan"))
    return result
