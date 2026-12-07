"""第12回 演習: データ構造の基礎体力 (スタック・キュー・木・グラフ)

このファイルの `TODO` の部分を書き換えて、関数を完成させてください。
動作確認は次のコマンドで行います (このファイルと同じフォルダで実行)。

    python3 check.py

check.py は「どの問題が合っているか」「どこが違うか」を日本語で表示します。
最初は全部「未着手」と表示されれば準備完了です。

ルール
- Python 3.12 以上、標準ライブラリだけを使います。
- 関数の名前と引数は変えないでください (check.py が呼び出せなくなります)。
- 各関数の docstring (説明文) に、入力と期待される出力の例があります。
- 必須は Q1, Q3, Q4, Q5, Q6, Q7, Q9, Q10, Q11, Q12 の10問です。
  Q2, Q8, Q13, Q14 は発展問題です。
"""
from collections import deque


# ======================================================================
# 第1部 スタック (stack): 「最後に入れたものを、最初に取り出す」
#   Python の list で作れます。
#     入れる:   stack.append(x)
#     取り出す: stack.pop()        # 一番最後に入れたものが出てくる
#     一番上を見る: stack[-1]
#     空かどうか:   len(stack) == 0
# ======================================================================

def balanced(text: str) -> bool:
    """Q1 (必須) かっこ ( ) と [ ] が正しく対応していれば True を返す。

    かっこ以外の文字は無視します。

    >>> balanced("(+ 1 (* 2 3))")
    True
    >>> balanced("([])")
    True
    >>> balanced("([)]")      # [ の後に ) が来て、種類が合わない
    False
    >>> balanced("(()")       # 最後に ( が1つ余る
    False
    >>> balanced("())")       # 閉じかっこが多すぎる
    False

    ヒント: 開きかっこはスタックに積む。閉じかっこが来たら、
    スタックの一番上が「同じ種類の開きかっこ」か確かめて取り出す。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def matching_pairs(text: str) -> list[tuple[int, int]]:
    """Q2 (発展) 対応する ( と ) の位置 (添字) の組を、閉じた順に返す。

    入力は ( と ) が正しく対応していると仮定してよい。

    >>> matching_pairs("(a(b)c)")
    [(2, 4), (0, 6)]
    >>> matching_pairs("()()")
    [(0, 1), (2, 3)]

    ヒント: スタックに「文字」ではなく「開きかっこの位置」を積む。
    for i, ch in enumerate(text): で位置と文字を同時に取り出せる。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


# ======================================================================
# 第2部 キュー (queue): 「最初に入れたものを、最初に取り出す」
#   collections.deque を使います。
#     入れる (後ろに並ぶ):    queue.append(x)
#     取り出す (先頭が出る):  queue.popleft()
#   list.pop(0) でも動きますが、長い列では遅くなります (第04回の内容)。
# ======================================================================

def round_robin(tasks: list[tuple[str, int]], quantum: int) -> list[str]:
    """Q3 (必須) 順番に少しずつ処理する「ラウンドロビン」で、終わった順に名前を返す。

    tasks は (名前, 必要な処理時間) の並び。先頭から順に処理する。
    1回に処理できるのは quantum だけ。
    - 残り時間が quantum 以下なら、その回で終わる (終わった順のリストに名前を追加)。
    - まだ残るなら、残り時間を quantum 減らして列の一番後ろに並び直す。

    >>> round_robin([("A", 3), ("B", 1), ("C", 2)], 1)
    ['B', 'C', 'A']
    >>> round_robin([("A", 3), ("B", 1), ("C", 2)], 2)
    ['B', 'C', 'A']
    >>> round_robin([("A", 1), ("B", 1)], 5)
    ['A', 'B']
    >>> round_robin([], 3)
    []

    ヒント: queue = deque(tasks) から始め、queue が空になるまで
    popleft() → 処理 → (残りがあれば) append() を繰り返す。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


# ======================================================================
# 第3部 木 (tree): 「親が1つ、子が0個以上」のつながり
#   1つの Node が1つの「箱」です。children は子の Node を並べた list です。
#   子が1つもない Node を「葉 (leaf)」、親がいない一番上を「根 (root)」と呼びます。
# ======================================================================

class Node:
    """木の1つの頂点。value は値、children は子の Node のリスト。"""

    def __init__(self, value, children=None):
        self.value = value
        self.children = children if children is not None else []

    def __repr__(self):
        return f"Node({self.value!r}, {len(self.children)} children)"


def make_tree() -> Node:
    """Q4 (必須) 次の木を Node で組み立て、根の Node を返す。

            社長
           /    \\
        営業部   開発部
        /         /  |  \\
     田中      鈴木 佐藤 高橋
                       |
                      山本

    - 子の並び順は図の左から右の順にする。
    - 文字列はこのとおりに書く (例: "営業部")。

    ヒント: 下 (葉) から作ると書きやすい。
        yamamoto = Node("山本")
        takahashi = Node("高橋", [yamamoto])
        ...
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def count_nodes(node: Node) -> int:
    """Q5 (必須) 木に含まれる Node の総数を返す。

    make_tree() の木なら 8。子のない Node 1つだけなら 1。

    ヒント (再帰): 「自分の1個」+「それぞれの子の木の Node 数の合計」。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def height(node: Node) -> int:
    """Q6 (必須) 木の高さ = 根から一番深い葉までの「辺 (矢印) の数」を返す。

    葉1つだけの木は 0。make_tree() の木は 3 (社長→開発部→高橋→山本)。

    ヒント (再帰): 葉なら 0。そうでなければ 1 + (子の高さの最大値)。
    max() に list を渡すと最大値が得られる。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def preorder(node: Node) -> list:
    """Q7 (必須) 行きがけ順 (preorder) で値を並べたリストを返す。

    行きがけ順 = 「自分」を先に書き、その後で子を左から順に同じやり方でたどる。
    make_tree() の木なら
    ['社長', '営業部', '田中', '開発部', '鈴木', '佐藤', '高橋', '山本']

    ヒント: result = [node.value] から始め、子ごとに result += preorder(子)。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def leaves(node: Node) -> list:
    """Q8 (発展) 葉 (子のない Node) の値だけを、左から右の順で返す。

    make_tree() の木なら ['田中', '鈴木', '佐藤', '山本']。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def evaluate(expr):
    """Q9 (必須) 入れ子のリストで表した「式の木」を計算して値を返す。

    - 数 (int / float) はそのまま値。
    - リスト [演算子, 引数1, 引数2, ...] は、引数をそれぞれ先に計算してから
      演算子を左から順に適用する。演算子は "+", "-", "*", "/" の4つ。
      引数は2個以上あると仮定してよい。

    >>> evaluate(7)
    7
    >>> evaluate(["+", 1, 2])
    3
    >>> evaluate(["+", 1, ["*", 2, 3]])        # 1 + (2 * 3)
    7
    >>> evaluate(["-", 10, 1, 2])              # (10 - 1) - 2
    7
    >>> evaluate(["*", ["+", 1, 2], ["-", 5, 3]])   # (1 + 2) * (5 - 3)
    6

    これは次回から作る Lisp の (+ 1 (* 2 3)) と同じ形の木です。

    ヒント (再帰):
        if isinstance(expr, (int, float)): return expr
        op = expr[0]
        values = [evaluate(x) for x in expr[1:]]   # 子を先に全部計算する
        result = values[0]
        for v in values[1:]: ...                   # 左から順に op を適用
    """
    # TODO: ここを書き換える
    raise NotImplementedError


# ======================================================================
# 第4部 グラフ (graph): 「点 (頂点) と線 (辺)」のつながり。親子の決まりはない。
#   隣接リスト (adjacency list) で表します。
#     graph = {"A": ["B", "C"], "B": ["A"], "C": ["A"]}
#   「A の隣は B と C」と読みます。無向グラフでは A-B の辺を
#   A の隣リストにも B の隣リストにも書きます。
# ======================================================================

def build_graph(vertices: list[str], edges: list[tuple[str, str]]) -> dict[str, list[str]]:
    """Q10 (必須) 頂点のリストと無向辺のリストから、隣接リストの dict を作る。

    - すべての頂点をキーにする (辺のない頂点は空リスト)。
    - 辺 (u, v) は、u の隣に v を、v の隣に u を追加する。
    - 隣の並び順は、edges に出てきた順にする。

    >>> build_graph(["A", "B", "C", "X"], [("A", "B"), ("A", "C")])
    {'A': ['B', 'C'], 'B': ['A'], 'C': ['A'], 'X': []}
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def degree(graph: dict[str, list[str]], v: str) -> int:
    """Q11 (必須) 頂点 v の次数 (つながっている辺の数) を返す。

    >>> degree({'A': ['B', 'C'], 'B': ['A'], 'C': ['A'], 'X': []}, "A")
    2
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def bfs_order(graph: dict[str, list[str]], start: str) -> list[str]:
    """Q12 (必須) 幅優先探索 (BFS) で、start から「発見した順」に頂点を並べて返す。

    - キュー (deque) を使う。start を発見済みにしてキューに入れる。
    - キューの先頭を取り出し、その隣を隣接リストの順に調べる。
      まだ発見していない頂点なら、発見済みにしてキューの後ろに入れる。
    - たどり着けない頂点は結果に入らない。

    講義のグラフ (exercises/12.md の図) で start="A" なら
    ['A', 'B', 'C', 'D', 'E', 'F', 'G']

    ヒント: 発見済みは set で管理する (seen = {start})。
    「キューに入れるとき」に発見済みにするのがコツ (二重に入れないため)。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def dfs_order(graph: dict[str, list[str]], start: str) -> list[str]:
    """Q13 (発展) 深さ優先探索 (DFS) で、訪問した順に頂点を並べて返す。

    「訪問したら、隣を隣接リストの順に見て、未訪問の隣があればすぐそちらへ深く進む。
    行き止まりになったら戻って次の隣を見る」という再帰の順番にする。

    講義のグラフで start="A" なら ['A', 'B', 'D', 'C', 'E', 'F', 'G']

    ヒント: 内側に関数 visit(v) を作り、visited.append(v) してから
    隣ごとに「未訪問なら visit(隣)」と呼ぶ。
    """
    # TODO: ここを書き換える
    raise NotImplementedError


def shortest_path(graph: dict[str, list[str]], start: str, goal: str):
    """Q14 (発展) 辺の数が最少の経路を頂点名のリストで返す。たどり着けなければ None。

    BFS で「誰から発見されたか」(parent) を記録し、goal から parent を
    逆にたどって、最後に反転する。start == goal なら [start]。

    講義のグラフで shortest_path(g, "A", "G") は ['A', 'C', 'E', 'G']
    shortest_path(g, "A", "X") は None
    """
    # TODO: ここを書き換える
    raise NotImplementedError


# ======================================================================
# 講義のグラフ (Q12〜Q14 の例で使う)。check.py もこのグラフを使います。
#   A - B,  A - C,  B - D,  C - D,  C - E,  E - F,  E - G,   X は孤立
# ======================================================================
LECTURE_VERTICES = ["A", "B", "C", "D", "E", "F", "G", "X"]
LECTURE_EDGES = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"),
                 ("C", "E"), ("E", "F"), ("E", "G")]


if __name__ == "__main__":
    # 自分で試したいことをここに書いてよい (check.py の判定には影響しません)。
    print("自分で試すときはここに print(...) を書きます。")
    print("採点の目安を見るには: python3 check.py")
