# 馬場・コース分析のデータ調査

2016〜2019年の平地13,308レースを対象に、手元の4つのCSVとJRA公開資料を確認した。

## 開催日と開催週

年・競馬場名・開催回数ごとに、初日の属する週を1とする。月曜始まりの経過週で数え、空き週も含める。144開催、競馬場別の延べ1,152日中73日で、開催日数を2で割って切り上げた値と異なった。2019年10月21日の第4回東京は第4日だが、この定義では第4週。

再現例（リポジトリ直下でPythonを実行）

```python
import pandas as pd

cols = ["レース日付", "競馬場名", "開催回数", "開催日数", "障害区分"]
df = pd.read_csv("data/raw/19860105-20210731_race_result.csv", usecols=cols,
                 parse_dates=["レース日付"])
days = df.loc[df["障害区分"].isna() & df["レース日付"].dt.year.between(2016, 2019)].drop_duplicates()
date = days["レース日付"]
keys = [date.dt.year, days["競馬場名"], days["開催回数"]]
monday = date - pd.to_timedelta(date.dt.weekday, unit="D")
week = (monday - monday.groupby(keys).transform("min")).dt.days // 7 + 1
print(len(days), days.groupby(keys).ngroups, (week != (days["開催日数"] + 1) // 2).sum())
```

## 外部資料との照合例

手元の「内・外・襷区分」は空欄、外、内2周のみ。芝の内柵位置や含水率は別途必要。2019年第2回東京の芝は次の両日とも全レース良だった。

| 日付 | 開催日 | 経過週 | 芝使用コース | ゴール前含水率 | 4角含水率 |
|---|---:|---:|---|---:|---:|
| 5月19日 | 10 | 5 | B | 15.7% | 15.1% |
| 5月25日 | 11 | 6 | C | 16.1% | 14.7% |

出典はJRAの[第10日](https://www.jra.go.jp/datafile/seiseki/report/2019/2019-2tokyo10.pdf)、[第11日](https://www.jra.go.jp/datafile/seiseki/report/2019/2019-2tokyo11.pdf)、[含水率](https://www.jra.go.jp/keiba/baba/gansui/2019pdf/tokyo02.pdf)。

今後は日付・競馬場・芝ダートで照合し、朝の測定値と各レース時点の馬場発表を区別する。含水率は2018年7月27日から公表。未公表は欠測として扱い、発走前の公表確認ができた値だけを予測に使う。コース替わりは開催回の境界にかかわらず、連続する使用記録で確認する。
