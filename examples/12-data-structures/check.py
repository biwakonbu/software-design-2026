"""第12回 演習の自己チェック。

使い方 (ds12.py と同じフォルダで):
    python3 check.py              # 同じフォルダの ds12.py を確かめる
    python3 check.py 自分の.py    # 別名のファイルを確かめる
    python3 check.py --only Q9    # 1問だけ確かめる

表示の意味:
    OK      … 用意した全ケースで期待どおり
    未着手  … まだ raise NotImplementedError のまま
    NG      … 期待と違う (入力・期待・実際を表示)
    エラー  … 実行中に例外が起きた (例外の種類と場所を表示)
    時間切れ … 2秒以内に終わらなかった (無限ループの可能性)

このチェックに通っても提出物の「説明」(trace12.md) は別に必要です。
"""
from __future__ import annotations

import copy
import importlib.util
import os
import sys
import threading
import traceback
from collections import deque
from pathlib import Path

TIME_LIMIT = 2.0

# ----------------------------------------------------------------------
# ケースの部品 (チェック用に独立して作る。ds12.py の答えは使わない)
# ----------------------------------------------------------------------
LECTURE_VERTICES = ["A", "B", "C", "D", "E", "F", "G", "X"]
LECTURE_EDGES = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"),
                 ("C", "E"), ("E", "F"), ("E", "G")]
LECTURE_GRAPH = {
    "A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D", "E"], "D": ["B", "C"],
    "E": ["C", "F", "G"], "F": ["E"], "G": ["E"], "X": [],
}
# 隣の並び順が違うと BFS/DFS の順番も変わることを確かめる別のグラフ
OTHER_GRAPH = {
    "1": ["3", "2"], "2": ["1", "4"], "3": ["1", "4"], "4": ["3", "2", "5"],
    "5": ["4"], "6": [],
}


def tree_from_tuple(mod, spec):
    """(値, [子...]) の入れ子タプルから、学生の Node クラスで木を作る。"""
    value, children = spec
    return mod.Node(value, [tree_from_tuple(mod, c) for c in children])


TREE_SMALL = ("r", [("a", []), ("b", [("c", []), ("d", [("e", [])])]), ("f", [])])
TREE_LEAF = ("only", [])
TREE_LINE = (1, [(2, [(3, [(4, [])])])])


# ----------------------------------------------------------------------
# 結果の表示
# ----------------------------------------------------------------------
class Result:
    OK, TODO, NG, ERROR, TIMEOUT = "OK", "未着手", "NG", "エラー", "時間切れ"

    def __init__(self, status, detail=""):
        self.status = status
        self.detail = detail


def short(value, limit=160):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ..."


def run_with_limit(func):
    """func() を別スレッドで動かし、TIME_LIMIT 秒で打ち切る。"""
    box = {}

    def target():
        try:
            box["value"] = func()
        except BaseException as exc:  # noqa: BLE001 学生コードの例外をすべて報告する
            box["error"] = exc
            box["tb"] = traceback.extract_tb(exc.__traceback__)

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(TIME_LIMIT)
    if thread.is_alive():
        return "timeout", None, None
    if "error" in box:
        return "error", box["error"], box["tb"]
    return "ok", box.get("value"), None


def where(tb, student_file):
    """例外が学生ファイルのどの行で起きたかを1行で返す。"""
    for frame in reversed(tb or []):
        if Path(frame.filename).resolve() == student_file:
            return f"{Path(frame.filename).name} の {frame.lineno} 行目: {frame.line}"
    return "場所は特定できませんでした"


def check_cases(student_file, cases, hint):
    """cases は (説明, 呼び出す関数, 期待値 or 判定関数) の並び。"""
    for label, call, expected in cases:
        status, value, tb = run_with_limit(call)
        if status == "timeout":
            return Result(Result.TIMEOUT, f"{label}\n      while の終了条件や、キューが空になるかを確認してください。")
        if status == "error":
            if isinstance(value, NotImplementedError):
                return Result(Result.TODO)
            return Result(Result.ERROR,
                          f"{label}\n      {type(value).__name__}: {value}\n      {where(tb, student_file)}")
        ok = expected(value) if callable(expected) else value == expected
        if not ok:
            shown = "(条件を満たすこと)" if callable(expected) else short(expected)
            return Result(Result.NG,
                          f"{label}\n      期待: {shown}\n      実際: {short(value)}\n      ヒント: {hint}")
    return Result(Result.OK)


# ----------------------------------------------------------------------
# 各問題のケース
# ----------------------------------------------------------------------
def problems(m, student_file):
    G = lambda: copy.deepcopy(LECTURE_GRAPH)  # noqa: E731 学生が隣接リストを壊しても次に影響しない
    O = lambda: copy.deepcopy(OTHER_GRAPH)    # noqa: E731

    def tree_values_ok(root):
        # make_tree の形を値と並び順で確かめる
        def shape(n):
            return (n.value, [shape(c) for c in n.children])
        return isinstance(root, m.Node) and shape(root) == (
            "社長", [("営業部", [("田中", [])]),
                     ("開発部", [("鈴木", []), ("佐藤", []), ("高橋", [("山本", [])])])])

    return [
        ("Q1", "必須", "balanced", "開きかっこを積み、閉じかっこで一番上と種類を照合。最後にスタックが空かも確認。", [
            ("balanced('(+ 1 (* 2 3))')", lambda: m.balanced("(+ 1 (* 2 3))"), True),
            ("balanced('([])')", lambda: m.balanced("([])"), True),
            ("balanced('([)]')", lambda: m.balanced("([)]"), False),
            ("balanced('(()')", lambda: m.balanced("(()"), False),
            ("balanced('())')", lambda: m.balanced("())"), False),
            ("balanced(')(')", lambda: m.balanced(")("), False),
            ("balanced('')  (空文字)", lambda: m.balanced(""), True),
            ("balanced('abc')  (かっこなし)", lambda: m.balanced("abc"), True),
            ("balanced('[(x)(y)]')", lambda: m.balanced("[(x)(y)]"), True),
        ]),
        ("Q2", "発展", "matching_pairs", "スタックには開きかっこの「位置」を積み、閉じたときに (開いた位置, 今の位置) を記録。", [
            ("matching_pairs('(a(b)c)')", lambda: m.matching_pairs("(a(b)c)"), [(2, 4), (0, 6)]),
            ("matching_pairs('()()')", lambda: m.matching_pairs("()()"), [(0, 1), (2, 3)]),
            ("matching_pairs('((()))')", lambda: m.matching_pairs("((()))"), [(2, 3), (1, 4), (0, 5)]),
            ("matching_pairs('')", lambda: m.matching_pairs(""), []),
        ]),
        ("Q3", "必須", "round_robin", "popleft で先頭を取り出し、残りがあれば残り時間を減らして append で後ろへ。", [
            ("round_robin([('A',3),('B',1),('C',2)], 1)", lambda: m.round_robin([("A", 3), ("B", 1), ("C", 2)], 1), ["B", "C", "A"]),
            ("round_robin([('A',3),('B',1),('C',2)], 2)", lambda: m.round_robin([("A", 3), ("B", 1), ("C", 2)], 2), ["B", "C", "A"]),
            ("round_robin([('A',1),('B',1)], 5)", lambda: m.round_robin([("A", 1), ("B", 1)], 5), ["A", "B"]),
            ("round_robin([], 3)", lambda: m.round_robin([], 3), []),
            ("round_robin([('P',5),('Q',2),('R',4)], 2)", lambda: m.round_robin([("P", 5), ("Q", 2), ("R", 4)], 2), ["Q", "R", "P"]),
            ("round_robin([('P',4),('Q',4)], 3)", lambda: m.round_robin([("P", 4), ("Q", 4)], 3), ["P", "Q"]),
        ]),
        ("Q4", "必須", "make_tree", "根は '社長'。子の並びは図の左から右。高橋の子が山本。", [
            ("make_tree() の形と値", lambda: m.make_tree(), tree_values_ok),
        ]),
        ("Q5", "必須", "count_nodes", "1 + (子それぞれの count_nodes の合計)。葉なら子がないので 1。", [
            ("count_nodes(葉1つ)", lambda: m.count_nodes(tree_from_tuple(m, TREE_LEAF)), 1),
            ("count_nodes(r の木: r,a,b,c,d,e,f)", lambda: m.count_nodes(tree_from_tuple(m, TREE_SMALL)), 7),
            ("count_nodes(一直線 1-2-3-4)", lambda: m.count_nodes(tree_from_tuple(m, TREE_LINE)), 4),
        ]),
        ("Q6", "必須", "height", "数えるのは「頂点」ではなく「辺」。葉は 0、それ以外は 1 + 子の高さの最大。", [
            ("height(葉1つ)", lambda: m.height(tree_from_tuple(m, TREE_LEAF)), 0),
            ("height(r の木)  r→b→d→e", lambda: m.height(tree_from_tuple(m, TREE_SMALL)), 3),
            ("height(一直線 1-2-3-4)", lambda: m.height(tree_from_tuple(m, TREE_LINE)), 3),
        ]),
        ("Q7", "必須", "preorder", "先に自分の値、その後で子を左から順に preorder。", [
            ("preorder(葉1つ)", lambda: m.preorder(tree_from_tuple(m, TREE_LEAF)), ["only"]),
            ("preorder(r の木)", lambda: m.preorder(tree_from_tuple(m, TREE_SMALL)), ["r", "a", "b", "c", "d", "e", "f"]),
            ("preorder(一直線)", lambda: m.preorder(tree_from_tuple(m, TREE_LINE)), [1, 2, 3, 4]),
        ]),
        ("Q8", "発展", "leaves", "子がなければ [自分の値]。あれば子の leaves を左から順につなげる。", [
            ("leaves(葉1つ)", lambda: m.leaves(tree_from_tuple(m, TREE_LEAF)), ["only"]),
            ("leaves(r の木)", lambda: m.leaves(tree_from_tuple(m, TREE_SMALL)), ["a", "c", "e", "f"]),
            ("leaves(一直線)", lambda: m.leaves(tree_from_tuple(m, TREE_LINE)), [4]),
        ]),
        ("Q9", "必須", "evaluate", "数ならそのまま。リストなら子を全部先に evaluate し、左から順に演算子を適用。", [
            ("evaluate(7)", lambda: m.evaluate(7), 7),
            ("evaluate(['+', 1, 2])", lambda: m.evaluate(["+", 1, 2]), 3),
            ("evaluate(['+', 1, ['*', 2, 3]])", lambda: m.evaluate(["+", 1, ["*", 2, 3]]), 7),
            ("evaluate(['-', 10, 1, 2])  (10-1)-2", lambda: m.evaluate(["-", 10, 1, 2]), 7),
            ("evaluate(['*', ['+', 1, 2], ['-', 5, 3]])", lambda: m.evaluate(["*", ["+", 1, 2], ["-", 5, 3]]), 6),
            ("evaluate(['/', 12, 2, 3])  (12/2)/3", lambda: m.evaluate(["/", 12, 2, 3]), 2),
            ("evaluate(['+', 1, 2, 3, 4, 5])", lambda: m.evaluate(["+", 1, 2, 3, 4, 5]), 15),
            ("evaluate(['-', ['+', 1, 2, ['*', 2, 3]], 3, 4, 5])", lambda: m.evaluate(["-", ["+", 1, 2, ["*", 2, 3]], 3, 4, 5]), -3),
        ]),
        ("Q10", "必須", "build_graph", "最初に全頂点を空リストで用意し、辺 (u, v) ごとに両方向へ append。", [
            ("build_graph(['A','B','C','X'], [('A','B'),('A','C')])",
             lambda: m.build_graph(["A", "B", "C", "X"], [("A", "B"), ("A", "C")]),
             {"A": ["B", "C"], "B": ["A"], "C": ["A"], "X": []}),
            ("build_graph(講義のグラフ)", lambda: m.build_graph(list(LECTURE_VERTICES), list(LECTURE_EDGES)), LECTURE_GRAPH),
            ("build_graph(['P'], [])", lambda: m.build_graph(["P"], []), {"P": []}),
        ]),
        ("Q11", "必須", "degree", "隣接リストの長さが次数。", [
            ("degree(講義のグラフ, 'C')", lambda: m.degree(G(), "C"), 3),
            ("degree(講義のグラフ, 'F')", lambda: m.degree(G(), "F"), 1),
            ("degree(講義のグラフ, 'X')", lambda: m.degree(G(), "X"), 0),
        ]),
        ("Q12", "必須", "bfs_order", "deque に start。popleft した頂点の隣を順に見て、未発見なら seen に足して append。", [
            ("bfs_order(講義のグラフ, 'A')", lambda: m.bfs_order(G(), "A"), ["A", "B", "C", "D", "E", "F", "G"]),
            ("bfs_order(講義のグラフ, 'F')", lambda: m.bfs_order(G(), "F"), ["F", "E", "C", "G", "A", "D", "B"]),
            ("bfs_order(講義のグラフ, 'X')", lambda: m.bfs_order(G(), "X"), ["X"]),
            ("bfs_order(別のグラフ, '1')", lambda: m.bfs_order(O(), "1"), ["1", "3", "2", "4", "5"]),
        ]),
        ("Q13", "発展", "dfs_order", "訪問 → 隣を順に見る → 未訪問ならすぐ再帰で深く進む。", [
            ("dfs_order(講義のグラフ, 'A')", lambda: m.dfs_order(G(), "A"), ["A", "B", "D", "C", "E", "F", "G"]),
            ("dfs_order(講義のグラフ, 'G')", lambda: m.dfs_order(G(), "G"), ["G", "E", "C", "A", "B", "D", "F"]),
            ("dfs_order(別のグラフ, '1')", lambda: m.dfs_order(O(), "1"), ["1", "3", "4", "2", "5"]),
        ]),
        ("Q14", "発展", "shortest_path", "BFS で parent[隣] = 今の頂点 を記録。goal から parent を戻って反転。", [
            ("shortest_path(講義のグラフ, 'A', 'G')", lambda: m.shortest_path(G(), "A", "G"), ["A", "C", "E", "G"]),
            ("shortest_path(講義のグラフ, 'D', 'F')", lambda: m.shortest_path(G(), "D", "F"), ["D", "C", "E", "F"]),
            ("shortest_path(講義のグラフ, 'B', 'B')", lambda: m.shortest_path(G(), "B", "B"), ["B"]),
            ("shortest_path(講義のグラフ, 'A', 'X')", lambda: m.shortest_path(G(), "A", "X"), None),
            ("shortest_path(別のグラフ, '1', '5')", lambda: m.shortest_path(O(), "1", "5"), ["1", "3", "4", "5"]),
        ]),
    ]


def load_student(path: Path):
    spec = importlib.util.spec_from_file_location("student_ds12", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv):
    only = None
    args = list(argv)
    if "--only" in args:
        i = args.index("--only")
        if i + 1 >= len(args):
            print("使い方: python3 check.py [ファイル] [--only Q番号]")
            return 2
        only = args[i + 1].upper()
        del args[i:i + 2]
    target = Path(args[0]) if args else Path(__file__).with_name("ds12.py")
    if not target.is_file():
        print(f"ファイルが見つかりません: {target}")
        print("ds12.py と同じフォルダで python3 check.py を実行してください。")
        return 2
    student_file = target.resolve()
    try:
        module = load_student(student_file)
    except SyntaxError as exc:
        print(f"文法エラーで読み込めません: {exc.filename} の {exc.lineno} 行目")
        print(f"  {exc.text.rstrip() if exc.text else ''}")
        print(f"  {exc.msg}  (かっこ・コロン・インデントを確認してください)")
        return 1
    except Exception as exc:  # noqa: BLE001
        tb = traceback.extract_tb(exc.__traceback__)
        print(f"読み込み中にエラー: {type(exc).__name__}: {exc}")
        print(f"  {where(tb, student_file)}")
        return 1

    missing = [name for name in ("Node", "balanced", "round_robin", "make_tree", "evaluate", "build_graph")
               if not hasattr(module, name)]
    if missing:
        print("関数やクラスの名前が見つかりません: " + ", ".join(missing))
        print("名前を変えていないか確認してください。")
        return 1

    print(f"チェック対象: {target}\n")
    counts = {"必須": [0, 0], "発展": [0, 0]}
    for qid, level, name, hint, cases in problems(module, student_file):
        if only and qid != only:
            continue
        if not hasattr(module, name):
            result = Result(Result.ERROR, f"関数 {name} が見つかりません")
        else:
            result = check_cases(student_file, cases, hint)
        counts[level][1] += 1
        if result.status == Result.OK:
            counts[level][0] += 1
        print(f"[{result.status:^4}] {qid:<3} ({level}) {name}")
        if result.detail:
            print(f"      {result.detail}")
    if not only:
        need, extra = counts["必須"], counts["発展"]
        print(f"\n必須 {need[0]}/{need[1]}   発展 {extra[0]}/{extra[1]}")
        if need[0] == need[1]:
            print("必須はすべて通りました。次は trace12.md の手書きトレースと説明を仕上げてください。")
        else:
            print("上から順に1問ずつ進めるのがおすすめです。 python3 check.py --only Q1 のように1問だけ確かめられます。")
    sys.stdout.flush()
    # 時間切れのスレッドが残っていても確実に終わるよう、os._exit で終了する
    all_ok = counts["必須"][0] == counts["必須"][1] and counts["発展"][0] == counts["発展"][1]
    os._exit(0 if all_ok else 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
