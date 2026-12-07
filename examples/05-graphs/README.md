# 第5回: グラフの隣接リスト

Python 3.12以上で、ルートから`python3 examples/05-graphs/graphs.py`を実行します。頂点は架空のID、辺は接続を表します。`dict[str, list[str]]`で全頂点をキーに持ち、孤立頂点は空リストです。

デモは閉路A–B–D–C–Aと孤立頂点X。BFSは`A B C D`、DFSは`A B D C`、AからDの最短経路は`[A,B,D]`です。同じ長さの経路が複数なら隣接リストの順で選びます。連結成分は`[A,B,C,D]`と`[X]`の2つです（プログラムの出力では「接続成分」と表示します）。

| 関数 | 結果・契約 |
| --- | --- |
| `bfs(graph, start)` | 到達可能な頂点を幅優先順に返す |
| `dfs(graph, start)` | 到達可能な頂点を深さ優先順に返す |
| `shortest_path(graph, start, goal)` | 辺数最小の経路1つ。到達不能は`None`、同頂点は`[start]` |
| `connected_components(graph)` | **無向グラフ専用**の連結成分。空グラフは`[]` |
| `validate_graph(graph, undirected=False)` | 全隣接先が定義済みか検査。指定時は逆向き辺も検査 |

未知の始点/終点、未定義の隣接先は`ValueError`。無向グラフは両方向を記述します。DFS/BFSは印（BFSは発見済み、DFSは訪問済み）を付けるので閉路、自分への辺、重複辺でも終了します。BFSはキューへ追加した時点で発見済みにし、`previous`（講義の `parent`）で前の頂点を記録して逆向きに経路を復元します。

隣接リストの項目の総数をLとすると、検査込みの時間は、辞書・集合の操作を平均O(1)とみなしてO(V+L)です。単純無向グラフではL=2Eなので、定数倍を省いてO(V+E)と書きます。同じ隣接先を重複して書いた入力では、Lが辺の数より大きくなり、その分だけ手間も増えます。発見済みの記録と戻り値はO(V)、検査時の逆向き辺の確認用集合はO(V+L)の追加領域を使います。

有向グラフの`bfs`/`dfs`/`shortest_path`は矢印の向きにだけ移動します。A→BがあってもB→Aは保証されず、有向グラフの強連結・弱連結はこの`connected_components`の対象外です。

**重み付きの最小費用問題とは区別してください。** A→Dが1辺100円、A→B→Dが2辺で各1円なら、辺数最小はA→Dでも費用最小は別です。時間・費用・乗換制約を扱う実路線には、この教材のBFSだけでは足りません。

検証: `python3 -m unittest discover -s tests -p test_foundations.py`。4頂点の無向グラフ64通りを列挙し、全始終点について単純経路の全探索と最短距離を照合します。

## 自習ガイド：コードを読む順番と期待値

講義第05回と同じ題材で、このフォルダのコードを自分で追うための補足です。講義から外した `connected_components` と `validate_graph` の説明も、この節に置きます。実行するのは冒頭と同じ `python3 examples/05-graphs/graphs.py` だけです。

### 読む順番

| 順 | 読むもの | 確かめること |
| --- | --- | --- |
| 1 | 校内マップの図 | 場所が頂点、通路が辺。図の位置や線の長さはデータではない |
| 2 | `DEMO_GRAPH` | キーが全頂点V。`graph["A"]` は1辺で行ける頂点だけ。隣接項目8個で無向辺4本 |
| 3 | `shortest_path` の探索部分 | 発見時に `previous` へ記録し、取り出した `vertex` が goal かを判定する |
| 4 | `shortest_path` の復元部分 | D→B→A→None とたどり、`path[::-1]` で `['A', 'B', 'D']` |
| 5 | `dfs` | `stack.pop()` で後入れ先出し。取り出し時に印を付けるので、候補が重複し得る |
| 6 | `connected_components` | 無向専用。`_bfs` が返す到達頂点のリストを1成分とし、`unseen` から除く |
| 7 | `validate_graph` | 隣接先が定義済みか。`undirected=True` のときは逆辺も検査する |

### 講義スライドとの名前の対応

| 役割 | 講義スライド | graphs.py |
| --- | --- | --- |
| 前の頂点の辞書 | `parent` | `previous` |
| 逆順にする | `path.reverse()`（その場で逆順） | `path[::-1]`（逆順の新しいリスト） |

取り出した頂点 `vertex`、復元中に今いる頂点 `cursor` は、講義と同じ名前です。

### 実行したときの出力

```text
BFS: ['A', 'B', 'C', 'D']
DFS: ['A', 'B', 'D', 'C']
A→D 最短経路: ['A', 'B', 'D']
接続成分: [['A', 'B', 'C', 'D'], ['X']]
有向グラフは辺の向きに従う。重み付き最小費用にはこのBFSを使わない。
```

BFSの `['A', 'B', 'C', 'D']` は取り出した順で、経路ではありません。BとCの間に辺がないからです。出力の「接続成分」は、講義の連結成分と同じ意味です。

### 境界の呼出しと期待値

`g = DEMO_GRAPH` とします。

| 呼出し | 期待値 |
| --- | --- |
| `shortest_path(g, "A", "A")` | `['A']` |
| `shortest_path(g, "A", "X")` | `None`（Xは定義済みで到達不能） |
| `shortest_path(g, "A", "Z")` | `ValueError`（未知の名前） |
| `dfs(g, "X")` | `['X']` |
| `connected_components({})` | `[]` |
| `validate_graph({"A": ["B"], "B": []}, undirected=True)` | `ValueError`（逆向きの辺がない） |

`previous` の初期値 `{start: None}` の None は「前の頂点なし」という印です。戻り値の `None`（到達不能）とは意味が違います。型注釈は実行時の検査ではありません。公開探索関数は入口で `validate_graph` を呼び、始点・終点を受け取る関数では、その名前がキーにあることも確認します。

### 演習の入力変更

| 変更 | 期待値 |
| --- | --- |
| B–Dを両方向から削除 | A→Dは `['A', 'C', 'D']` |
| さらにC–Dも削除（Dは値 `[]` で残す） | A→Dは `None` |
| 有向 `{"A": ["B"], "B": ["D"], "D": []}` | A→Dは `['A', 'B', 'D']`、D→Aは `None` |

表の有向データには逆辺がないため、`connected_components` の検査で `ValueError` になります。

### connected_components の手順

`unseen = set(graph)` で全頂点を「まだどの成分にも入っていない」状態にし、`for vertex in graph` で辞書の挿入順 A, B, C, D, X に回ります。順序を持たない `unseen` を回さないので、結果の順が決まります。

| vertex | 判断 | 処理後の unseen |
| --- | --- | --- |
| A | 未所属。`_bfs` が `['A', 'B', 'C', 'D']` | {X} |
| B, C, D | 所属済みなので飛ばす | {X} |
| X | 未所属。`_bfs` が `['X']` | 空の集合 |

`_bfs` が返す到達頂点のリストを1成分として追加し、`difference_update` で `unseen` から除きます。先頭の `_` は、モジュール内部の補助関数という命名の慣習です。検査（`validate_graph(graph, undirected=True)`）は最初の1回だけです。

### validate_graph の検査

`graph.items()` で頂点と隣接リストの組を順に読み、隣接先がキーにない名前なら `ValueError` にします。`*,` より後ろの `undirected` は、名前を付けて渡す引数（キーワード専用引数）です。`undirected=True` のときは、`adjacency_sets`（各隣接リストを set にした写し）で逆向きの辺があるかも調べます。

### 追加領域の補足

`validate_graph` は `undirected=False` のときも、最初に `adjacency_sets` を作ります。そのため、すべての公開関数が O(V + L) の追加領域を使います（単純無向グラフでは O(V + E)）。探索本体の `queue`・`previous`・`visited` は O(V) です。`dfs` の `stack` には同じ頂点の候補が重複して入るので、O(V) に収まるとは限りません。
