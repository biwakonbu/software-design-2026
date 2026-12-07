# 第12回：データ構造の基礎体力（演習用コード）

このフォルダだけで動きます。Python 3.12 以上と標準ライブラリだけを使います。課題文は [exercises/12.md](../../exercises/12.md) にあります。

## 入っているもの

| ファイル | 役割 | 編集するか |
| --- | --- | --- |
| `ds12.py` | 問題の関数が並ぶ作業用ファイル。`TODO` を書き換える | する |
| `check.py` | 自己チェック。合否と、違った箇所の入力・期待・実際を表示する | しない |
| `trace12.md` | 手で追う記録と説明のテンプレート | する |

## 使い方

```sh
cp -r examples/12-data-structures work12
cd work12
python3 check.py
python3 check.py --only Q1
```

1 行目でフォルダを作業用にコピーします。元のフォルダは書き換えずに残してください。最初の `python3 check.py` では、全問が「未着手」と表示されれば準備完了です。1 問ずつ進めるときは、4 行目のように `--only` を付けます。

Windows で `python3` が見つからない場合は、`python` または `py` に置き換えてください。

## 問題の一覧

| 部 | 問題 | 必須／発展 | 使うデータ構造 |
| --- | --- | --- | --- |
| 1 スタック | Q1 `balanced` | 必須 | list（append / pop） |
| 1 スタック | Q2 `matching_pairs` | 発展 | list に位置を積む |
| 2 キュー | Q3 `round_robin` | 必須 | deque（append / popleft） |
| 3 木 | Q4 `make_tree` | 必須 | Node と children |
| 3 木 | Q5 `count_nodes`、Q6 `height`、Q7 `preorder` | 必須 | 再帰 |
| 3 木 | Q8 `leaves` | 発展 | 再帰 |
| 3 木 | Q9 `evaluate` | 必須 | 入れ子リストの木、再帰 |
| 4 グラフ | Q10 `build_graph`、Q11 `degree` | 必須 | dict の隣接リスト |
| 4 グラフ | Q12 `bfs_order` | 必須 | deque と set |
| 4 グラフ | Q13 `dfs_order`、Q14 `shortest_path` | 発展 | 再帰、parent 辞書 |

## check.py の表示

| 表示 | 意味 | 次にすること |
| --- | --- | --- |
| `OK` | 用意した全ケースで期待どおり | 次の問題へ進む |
| `未着手` | `raise NotImplementedError` のまま | `TODO` を書き換える |
| `NG` | 入力・期待・実際を表示 | 入力を手で追い、どこで食い違うかを探す |
| `エラー` | 例外の種類と、ファイルの何行目かを表示 | 表示された行を読む |
| `時間切れ` | 2 秒で終わらなかった | while の終了条件と、キューが減っているかを確認する |

`check.py` には、問題文にない入力も入っています。例の答えだけを `return` で返すと、別の入力で NG になります。

## 第13回とのつながり

Q1 のスタックは、Lisp の読取器が `(` と `)` の対応をとる仕組みと同じです。Q9 の `evaluate` は、Lisp の評価器が `(+ 1 (* 2 3))` を計算する仕組みと同じです。第13回は、ここで作った 2 つの関数を土台にして Lisp を作り始めます。
