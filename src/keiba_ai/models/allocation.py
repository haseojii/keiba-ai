"""単勝・複勝の候補を、発走前に一度だけ配分する仮想実験。"""

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from .pace_scenarios import PACES


def allocate(race, offers, budget, caution=0.0):
    """各展開の条件付き期待払戻の最低値に caution の重みを置く。"""
    if budget < 100 or budget % 100 or not 0 <= caution <= 1:
        raise ValueError("予算は正の100円単位、慎重度は0〜1で指定してください")
    if race["レースID"].nunique() != 1 or race["馬番"].duplicated().any():
        raise ValueError("1レース分の予測を指定してください")
    horses = race.set_index("馬番")
    weights = race[[p + "確率" for p in PACES]].iloc[0].to_numpy(float)
    if not np.isclose(weights.sum(), 1) or (weights < 0).any() or not offers:
        raise ValueError("展開確率または候補が不正です")
    returns = []
    for (number, kind), odds in offers.items():
        if kind not in ("単勝", "複勝") or not np.isfinite(odds) or odds < 1:
            raise ValueError("券種または推定払戻倍率が不正です")
        outcome = "勝率" if kind == "単勝" else "3着以内"
        returns.append([odds * horses.loc[number, p + outcome] for p in PACES])
    matrix = np.array(returns).T
    # 最後の変数は全展開の期待払戻の下限。残りは各候補の購入単位数。
    n = len(offers)
    units = budget // 100
    solution = milp(
        c=-np.r_[(1 - caution) * (weights @ matrix), caution],
        integrality=[1] * n + [0],
        bounds=Bounds(0, np.inf),
        constraints=[
            LinearConstraint([1] * n + [0], units, units),
            LinearConstraint(np.column_stack([matrix, -np.ones(3)]), 0, np.inf),
        ],
        options={"mip_rel_gap": 0.0},
    )
    if not solution.success:
        raise ValueError(solution.message)
    amounts = np.rint(solution.x[:-1]).astype(int) * 100
    scenarios = matrix @ amounts
    return dict(zip(offers, amounts.tolist())), dict(zip(PACES, scenarios.tolist())), float(weights @ scenarios)
