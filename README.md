# keiba-ai

競馬予測AIを、再現可能な小さなステップで育てる学習用プロジェクトです。

## プロジェクト概要

このリポジトリは、いきなり複雑な画像/動画モデルに進まず、まずは表データのベースラインを確立してから段階的に拡張する方針です。

## Quick Start

### 1. 依存パッケージをインストール

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. ベースライン学習を実行

```bash
python scripts/train_baseline.py
```

実行例:

```text
=== Baseline Training Result ===
accuracy: 0.5000
train size: 8
test size: 2
```

## 開発ポリシー（要約）

- まずは小さく作る（過剰設計を避ける）
- 重要ロジックは `src/` に置く（notebook 依存にしない）
- 変更理由を説明できるようにする
- 再現性を重視する（同じ手順で実行できる状態を保つ）
- 初学者が読めるコードを優先する

詳細ルールは [AGENTS.md](AGENTS.md) を参照してください。

## 現在のベースライン

- 入力: `data/processed/baseline_sample.csv`
- データ読み込み: `src/keiba_ai/data/load_data.py`
- 特徴量構築: `src/keiba_ai/features/build_features.py`
- 学習: `src/keiba_ai/models/train_baseline.py`（RandomForestClassifier）
- 実行入口: `scripts/train_baseline.py`

現在の学習フローは `load_data -> build_features -> train_baseline_model` です。

## ロードマップ（短期）

学習の目標と、予測・予算配分を分けて比較する手順は [2027年のモデル比較計画](docs/model_comparison_2027.md) にまとめています。

1. 表データベースラインの安定化（現状）
2. 特徴量エンジニアリングの追加
3. 回収率（ROI）評価の導入
4. パドック画像/動画解析へ拡張

## 実データ取り込み準備

- 実データCSVは `data/raw/` に配置（大容量ファイルはGit管理しない）
- データ理解は `scripts/inspect_data.py` で開始

```bash
python scripts/inspect_data.py data/raw/your_dataset.csv
```

- 確認結果や仮説は `docs/data_notes.md` に記録

### 最初の実データ確認手順

1. `scripts/inspect_data.py` で列名・shape・欠損を確認する
2. `docs/data_notes.md` で target候補 / feature候補 / leakage候補を整理する
3. 次のPRで最小real-data baseline実装へ進む

## Features層を入れた理由

このプロジェクトでの「features」は、モデルに渡す学習用テーブルを作る責務です。
今はほぼ素通しですが、先に層を分けておくことで、将来Kaggleの実データに合わせた前処理や特徴量追加を
`models/` や `scripts/` を大きく崩さずに進められます。

## 主要ディレクトリ（責務ベース）

- `src/keiba_ai/data/`: データ読み込み・保存
- `src/keiba_ai/features/`: 特徴量作成
- `src/keiba_ai/models/`: 学習・推論
- `src/keiba_ai/evaluation/`: 評価指標・評価処理
- `scripts/`: 実行スクリプト
- `tests/`: テスト

## ログ運用（軽量）

[馬場特徴量の比較と欠損点検](logs/experiments/2026-12-26_going_ablation.md) は `python -X utf8 scripts/ablate_going.py` で再現できます。

[馬場状態・ペースと逃げ馬の成績](logs/experiments/2026-12-18_going_v1.md) は `python -X utf8 scripts/eda_going.py` で再現できます。

[開催週・馬場状態と3角位置別の成績](logs/experiments/2026-12-17_meeting_v1.md) は `python -X utf8 scripts/eda_meeting.py` で再現できます。

[4角併走馬の比較と直線進路の研究計画](logs/experiments/2026-12-17_track_bias_v1.md) は `python -X utf8 scripts/eda_track_bias.py` で集計できます。

展開別の勝率・3着以内率と仮想配分は [展開シナリオ実験](logs/experiments/2026-12-17_scenarios_v1.md) を参照してください。

ペースと位置取りの分析は `python -X utf8 scripts/eda_pace.py` で再現できます。[判定基準と結果](logs/experiments/2026-12-17_pace_v1.md) も参照してください。

最初の探索的データ分析は `python -X utf8 scripts/eda_previous_finish.py` で再現できます。
[前走の上がり順位と次走の3着以内率](logs/experiments/2026-12-17_previous_finish_v1.md) に集計条件・結果・考察を記録しました。
テストは `python -m unittest discover -s tests -v` で実行します。

- `logs/experiments/`: 実験実行の記録（条件・結果・メモ）
- `logs/prs/`: PRの要約記録（変更内容・設計判断・学び・次ステップ）

重い実験管理ツールは使わず、まずはMarkdownログで反復履歴を残します。
