"""自分の Lisp (mylisp.py) の自己チェック。

使い方 (mylisp.py と同じフォルダで):
    python3 check.py --stage 13          # 第13回: 読む・木にする・四則
    python3 check.py --stage 14          # 第14回: 変数・print・比較・if・while
    python3 check.py --stage 14+         # 第14回の発展: defun
    python3 check.py --stage final       # 最終課題のチェック式
    python3 check.py --stage all         # 全部
    python3 check.py 自分の.py --stage 13 # 別名のファイルを確かめる

表示の意味:
    OK / 未着手 / NG (入力・期待・実際) / エラー (例外と行番号) / 時間切れ (2秒)
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import sys
import threading
import traceback
from pathlib import Path

TIME_LIMIT = 2.0


class Result:
    OK, TODO, NG, ERROR, TIMEOUT = "OK", "未着手", "NG", "エラー", "時間切れ"

    def __init__(self, status, detail=""):
        self.status = status
        self.detail = detail


def short(value, limit=200):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ..."


def run_with_limit(func):
    box = {}

    def target():
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                box["value"] = func()
        except BaseException as exc:  # noqa: BLE001 学生コードの例外をすべて報告する
            box["error"] = exc
            box["tb"] = traceback.extract_tb(exc.__traceback__)
        box["stdout"] = out.getvalue()

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(TIME_LIMIT)
    if thread.is_alive():
        return "timeout", None, None, ""
    if "error" in box:
        return "error", box["error"], box["tb"], box.get("stdout", "")
    return "ok", box.get("value"), None, box.get("stdout", "")


def where(tb, student_file):
    for frame in reversed(tb or []):
        if Path(frame.filename).resolve() == student_file:
            return f"{Path(frame.filename).name} の {frame.lineno} 行目: {frame.line}"
    return "場所は特定できませんでした"


# ----------------------------------------------------------------------
# ケースの書き方
#   ("説明", 呼び出す関数, 期待)  期待は次のどれか
#     値                     … 戻り値が等しいこと
#     ("raises", "LispError") … LispError が送出されること
#     ("prints", "0\n1\n")    … 標準出力がこの文字列であること
#     ("text", "75")          … 戻り値を to_text した文字列がこれであること
# ----------------------------------------------------------------------

def check_cases(m, student_file, cases, hint):
    for label, call, expected in cases:
        status, value, tb, out = run_with_limit(call)
        if status == "timeout":
            return Result(Result.TIMEOUT, f"{label}\n      while の条件が変わっているか、ループが進んでいるかを確認してください。")
        wants_error = isinstance(expected, tuple) and expected[0] == "raises"
        if status == "error":
            if isinstance(value, NotImplementedError):
                return Result(Result.TODO, where_todo(tb, student_file))
            if wants_error and type(value).__name__ == expected[1]:
                continue
            return Result(Result.ERROR,
                          f"{label}\n      {type(value).__name__}: {value}\n      {where(tb, student_file)}\n      ヒント: {hint}")
        if wants_error:
            return Result(Result.NG, f"{label}\n      期待: {expected[1]} を raise する\n      実際: {short(value)} を返した\n      ヒント: {hint}")
        if isinstance(expected, tuple) and expected[0] == "prints":
            ok, actual, shown = out == expected[1], out, expected[1]
        elif isinstance(expected, tuple) and expected[0] == "text":
            actual = m.to_text(value)
            ok, shown = actual == expected[1], expected[1]
        else:
            ok, actual, shown = (value == expected and type(value) is type(expected)), value, expected
        if not ok:
            return Result(Result.NG, f"{label}\n      期待: {short(shown)}\n      実際: {short(actual)}\n      ヒント: {hint}")
    return Result(Result.OK)


def where_todo(tb, student_file):
    for frame in reversed(tb or []):
        if Path(frame.filename).resolve() == student_file and frame.name != "evaluate":
            return f"      (まだ TODO のまま: {frame.name})"
    return ""


def checks(m):
    def run(text):
        return lambda: m.run(text, m.make_global_env())

    S = m.String
    return [
        # ---------------- 第13回 ----------------
        ("13", "13-1", "tokenize", "空白は捨てる、( と ) は 1 文字で 1 トークン、それ以外は区切りまでをまとめる。", [
            ("tokenize('(+ 1 2)')", lambda: m.tokenize("(+ 1 2)"), ["(", "+", "1", "2", ")"]),
            ("tokenize('(+ 1 (* 2 3))')", lambda: m.tokenize("(+ 1 (* 2 3))"), ["(", "+", "1", "(", "*", "2", "3", ")", ")"]),
            ("tokenize('  (+   10\\n 200)  ')  空白・改行が多い", lambda: m.tokenize("  (+   10\n 200)  "), ["(", "+", "10", "200", ")"]),
            ("tokenize('(setq amount 1.5)')", lambda: m.tokenize("(setq amount 1.5)"), ["(", "setq", "amount", "1.5", ")"]),
            ("tokenize('42')", lambda: m.tokenize("42"), ["42"]),
            ("tokenize('')", lambda: m.tokenize(""), []),
        ]),
        ("13", "13-1+", "tokenize (文字列とコメント)", '" から次の " までを 1 トークン。; から行末は捨てる。', [
            ("tokenize('(print \"Hello World!\")')", lambda: m.tokenize('(print "Hello World!")'), ["(", "print", '"Hello World!"', ")"]),
            ("tokenize('(+ 1 2) ; memo')", lambda: m.tokenize("(+ 1 2) ; memo"), ["(", "+", "1", "2", ")"]),
            ("tokenize('\"a (b) c\"')  文字列の中のかっこ", lambda: m.tokenize('"a (b) c"'), ['"a (b) c"']),
        ]),
        ("13", "13-2", "parse", "stack = [[]]。( で新しいリストを積み、) で取り出して親に入れる。", [
            ("parse('(+ 1 2)')", lambda: m.parse("(+ 1 2)"), [["+", 1, 2]]),
            ("parse('(+ 1 (* 2 3))')", lambda: m.parse("(+ 1 (* 2 3))"), [["+", 1, ["*", 2, 3]]]),
            ("parse('(- (+ 1 2 (* 2 3)) 3 4 5)')", lambda: m.parse("(- (+ 1 2 (* 2 3)) 3 4 5)"), [["-", ["+", 1, 2, ["*", 2, 3]], 3, 4, 5]]),
            ("parse('(setq x 1) (print x)')  式が 2 つ", lambda: m.parse("(setq x 1) (print x)"), [["setq", "x", 1], ["print", "x"]]),
            ("parse('42')", lambda: m.parse("42"), [42]),
            ("parse('(+ 1 2')  閉じていない", lambda: m.parse("(+ 1 2"), ("raises", "LispError")),
            ("parse('(+ 1 2))')  閉じかっこが多い", lambda: m.parse("(+ 1 2))"), ("raises", "LispError")),
        ]),
        ("13", "13-3", "evaluate_args", "[evaluate(a, env) for a in args]。子が木なら、そこで再帰する。", [
            ("evaluate_args([1, 2.5], env)", lambda: m.evaluate_args([1, 2.5], m.make_global_env()), [1, 2.5]),
            ("evaluate_args([], env)", lambda: m.evaluate_args([], m.make_global_env()), []),
        ]),
        ("13", "13-4", "arithmetic", "result = values[0] から左へ順に。/ は割り切れる整数どうしなら //。", [
            ("arithmetic('+', [1, 20, 300])", lambda: m.arithmetic("+", [1, 20, 300]), 321),
            ("arithmetic('-', [96, 20, 1, 1])", lambda: m.arithmetic("-", [96, 20, 1, 1]), 74),
            ("arithmetic('*', [2, 3, 4])", lambda: m.arithmetic("*", [2, 3, 4]), 24),
            ("arithmetic('/', [10, 2, 2, 2])", lambda: m.arithmetic("/", [10, 2, 2, 2]), 1.25),
            ("arithmetic('/', [12, 3])  割り切れる → 整数", lambda: m.arithmetic("/", [12, 3]), 4),
            ("arithmetic('-', [5])  引数 1 個", lambda: m.arithmetic("-", [5]), 5),
            ("arithmetic('/', [1, 0])", lambda: m.arithmetic("/", [1, 0]), ("raises", "LispError")),
            ("arithmetic('+', [])", lambda: m.arithmetic("+", []), ("raises", "LispError")),
            ("arithmetic('+', [1, String('a')])  数でない", lambda: m.arithmetic("+", [1, S("a")]), ("raises", "LispError")),
        ]),
        ("13", "13-5", "四則の総合 (run)", "tokenize → parse → evaluate がつながっているか。手で木を描いて確かめる。", [
            ("(+ 1 (* 2 3))", run("(+ 1 (* 2 3))"), 7),
            ("(* (+ 1 2) (- 5 3))", run("(* (+ 1 2) (- 5 3))"), 6),
            ("(- (+ 1 2 (* 2 3)) 3 4 5)", run("(- (+ 1 2 (* 2 3)) 3 4 5)"), -3),
            ("(/ (* 3 4) (+ 1 1))", run("(/ (* 3 4) (+ 1 1))"), 6),
        ]),
        # ---------------- 第14回 ----------------
        ("14", "14-1", "Env.lookup", "env = self から始め、table になければ env = env.parent。None まで来たら LispError。", [
            ("大域に x=1 を入れて lookup('x')", lambda: _env_lookup(m), 1),
            ("内側の表になく、外側にある名前", lambda: _env_lookup_parent(m), 2),
            ("どこにもない名前", lambda: m.make_global_env().lookup("nothing"), ("raises", "LispError")),
        ]),
        ("14", "14-2", "Env.set", "外側へたどって見つかった表を書き換える。見つからなければ自分の表に作る。", [
            ("set('x', 5) の後 lookup('x')", lambda: _env_set(m), 5),
            ("外側にある名前を内側から set すると外側が変わる", lambda: _env_set_parent(m), 9),
        ]),
        ("14", "14-3", "setq と変数", "式だけ evaluate して env.set(名前, 値)。値を返す。", [
            ("(setq amount 10)", run("(setq amount 10)"), 10),
            ("(setq amount 10) (+ 10 amount)", run("(setq amount 10) (+ 10 amount)"), 20),
            ("(setq x (+ 1 2)) (setq x (* x x)) x", run("(setq x (+ 1 2)) (setq x (* x x)) x"), 9),
            ("(+ 1 nothing)  未定義", run("(+ 1 nothing)"), ("raises", "LispError")),
        ]),
        ("14", "14-4", "compare", "正しければ 't'、正しくなければ None。", [
            ("compare('<', [0, 10])", lambda: m.compare("<", [0, 10]), "t"),
            ("compare('<', [10, 0])", lambda: m.compare("<", [10, 0]), None),
            ("compare('=', [3, 3])", lambda: m.compare("=", [3, 3]), "t"),
            ("compare('>', [3, 3])", lambda: m.compare(">", [3, 3]), None),
            ("compare('>=', [3, 3])", lambda: m.compare(">=", [3, 3]), "t"),
        ]),
        ("14", "14-4+", "print", "print は値を表示して None を返す (evaluate に実装済み)。evaluate_args が必要。", [
            ("(print 10)", run("(print 10)"), ("prints", "10\n")),
            ('(print "Hello World!")', run('(print "Hello World!")'), ("prints", "Hello World!\n")),
            ("(print (+ 1 2))", run("(print (+ 1 2))"), ("prints", "3\n")),
        ]),
        ("14", "14-5", "if", "条件だけ先に計算し、選んだ方の式だけを計算する。", [
            ('(setq amount 10) (if (< 0 amount) amount "0円です")', run('(setq amount 10) (if (< 0 amount) amount "0円です")'), 10),
            ('(setq amount 0) (if (< 0 amount) amount "0円です")', run('(setq amount 0) (if (< 0 amount) amount "0円です")'), ("text", '"0円です"')),
            ("(if (= 1 1) 7 (/ 1 0))  選ばない方は計算しない", run("(if (= 1 1) 7 (/ 1 0))"), 7),
            ("(if (= 1 2) (/ 1 0) 8)", run("(if (= 1 2) (/ 1 0) 8)"), 8),
            ("(if 0 1 2)  0 も真", run("(if 0 1 2)"), 1),
            ("(if nil 1)  偽の式がない", run("(if nil 1)"), None),
        ]),
        ("14", "14-6", "while", "条件を毎回計算し直し、真の間は本体を順に計算する。None を返す。", [
            ("(setq i 0) (while (< i 5) (print i) (setq i (+ i 1)))",
             run("(setq i 0) (while (< i 5) (print i) (setq i (+ i 1)))"), ("prints", "0\n1\n2\n3\n4\n")),
            ("(setq i 0) (setq s 0) (while (< i 4) (setq i (+ i 1)) (setq s (+ s i))) s",
             run("(setq i 0) (setq s 0) (while (< i 4) (setq i (+ i 1)) (setq s (+ s i))) s"), 10),
            ("(while nil (print 1))  1 回も回らない", run("(while nil (print 1))"), ("prints", "")),
        ]),
        # ---------------- 第14回 発展 ----------------
        ("14+", "14-7", "defun", "Function(名前, 仮引数, 本体のリスト, env) を env.set する。名前を返す。", [
            ("(defun sum (a b c) (+ a b c))", run("(defun sum (a b c) (+ a b c))"), "sum"),
        ]),
        ("14+", "14-8", "関数呼び出し", "local = Env(func.env) に仮引数を入れ、本体を local で評価する。", [
            ("(defun sum (a b c) (+ a b c)) (sum 1 2 3)", run("(defun sum (a b c) (+ a b c)) (sum 1 2 3)"), 6),
            ("(setq a 100) (defun f (a) (* a 2)) (f 3) a  外の a は変わらない",
             run("(setq a 100) (defun f (a) (* a 2)) (f 3) a"), 100),
            ("(defun fact (n) (if (= n 0) 1 (* n (fact (- n 1))))) (fact 5)",
             run("(defun fact (n) (if (= n 0) 1 (* n (fact (- n 1))))) (fact 5)"), 120),
            ("(defun sq (x) (* x x)) (sq 1 2)  引数の数が違う", run("(defun sq (x) (* x x)) (sq 1 2)"), ("raises", "LispError")),
            ("(nothing 1)  関数でない", run("(nothing 1)"), ("raises", "LispError")),
        ]),
        # ---------------- 最終課題のチェック式 ----------------
        ("final", "F-1", "必須: 四則", "第13回の範囲。", [
            ("(+ 1 20 300 4000 50000)", run("(+ 1 20 300 4000 50000)"), 54321),
            ("(* 1 1 5 1 1 1 7 1 1 1 11)", run("(* 1 1 5 1 1 1 7 1 1 1 11)"), 385),
            ("(- 96 20 1 1)", run("(- 96 20 1 1)"), 74),
            ("(/ 10 2 2 2)", run("(/ 10 2 2 2)"), 1.25),
            ("(+ 20 5 (- 10 5 3) (* 3 4 (/ 12 3)))", run("(+ 20 5 (- 10 5 3) (* 3 4 (/ 12 3)))"), 75),
        ]),
        ("final", "F-2", "必須: print と変数", "第14回の範囲。", [
            ("(print 10)", run("(print 10)"), ("prints", "10\n")),
            ("(setq amount 10) (+ 10 amount)", run("(setq amount 10) (+ 10 amount)"), 20),
        ]),
        ("final", "F-3", "オプション: if と比較", "第14回の範囲。", [
            ('(setq amount 10) (if (< 0 amount) amount "0円です")', run('(setq amount 10) (if (< 0 amount) amount "0円です")'), 10),
            ('(setq amount 0) (if (< 0 amount) amount "0円です")', run('(setq amount 0) (if (< 0 amount) amount "0円です")'), ("text", '"0円です"')),
        ]),
        ("final", "F-4", "オプション: while", "第14回の範囲。", [
            ("(setq i 0) (while (< i 5) (print i) (setq i (+ i 1)))",
             run("(setq i 0) (while (< i 5) (print i) (setq i (+ i 1)))"), ("prints", "0\n1\n2\n3\n4\n")),
        ]),
        ("final", "F-5", "オプション: 関数定義", "第14回の発展。", [
            ("(defun sum (a b c) (+ a b c)) (sum 1 2 3)", run("(defun sum (a b c) (+ a b c)) (sum 1 2 3)"), 6),
        ]),
    ]


def _env_lookup(m):
    env = m.make_global_env()
    env.table["x"] = 1
    return env.lookup("x")


def _env_lookup_parent(m):
    outer = m.make_global_env()
    outer.table["y"] = 2
    inner = m.Env(outer)
    return inner.lookup("y")


def _env_set(m):
    env = m.make_global_env()
    env.set("x", 5)
    return env.lookup("x")


def _env_set_parent(m):
    outer = m.make_global_env()
    outer.table["z"] = 1
    inner = m.Env(outer)
    inner.set("z", 9)
    if "z" in inner.table:
        return "内側の表に z が新しくできてしまった"
    return outer.table["z"]


STAGES = {"13": {"13"}, "14": {"14"}, "14+": {"14+"}, "final": {"final"},
          "all": {"13", "14", "14+", "final"}}


def main(argv):
    args = list(argv)
    stage = "13"
    if "--stage" in args:
        i = args.index("--stage")
        if i + 1 >= len(args) or args[i + 1] not in STAGES:
            print("使い方: python3 check.py [ファイル] --stage 13|14|14+|final|all")
            return 2
        stage = args[i + 1]
        del args[i:i + 2]
    target = Path(args[0]) if args else Path(__file__).with_name("mylisp.py")
    if not target.is_file():
        print(f"ファイルが見つかりません: {target}")
        return 2
    student_file = target.resolve()
    spec = importlib.util.spec_from_file_location("student_mylisp", student_file)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except SyntaxError as exc:
        print(f"文法エラーで読み込めません: {exc.filename} の {exc.lineno} 行目")
        print(f"  {exc.text.rstrip() if exc.text else ''}")
        print(f"  {exc.msg}  (かっこ・コロン・インデントを確認してください)")
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"読み込み中にエラー: {type(exc).__name__}: {exc}")
        print(f"  {where(traceback.extract_tb(exc.__traceback__), student_file)}")
        return 1
    needed = ["tokenize", "parse", "evaluate", "evaluate_args", "arithmetic", "make_global_env",
              "run", "to_text", "Env", "String", "LispError"]
    missing = [n for n in needed if not hasattr(module, n)]
    if missing:
        print("関数やクラスの名前が見つかりません: " + ", ".join(missing))
        return 1

    print(f"チェック対象: {target}   範囲: --stage {stage}\n")
    passed = total = 0
    for level, qid, name, hint, cases in checks(module):
        if level not in STAGES[stage]:
            continue
        result = check_cases(module, student_file, cases, hint)
        total += 1
        passed += result.status == Result.OK
        print(f"[{result.status:^4}] {qid:<5} {name}")
        if result.detail:
            print(f"      {result.detail.strip() if result.status == Result.TODO else result.detail}")
    print(f"\n{passed}/{total} 項目 OK")
    if passed == total:
        nxt = {"13": "第14回の範囲は --stage 14 で確かめられます。", "14": "発展の defun は --stage 14+ です。"}.get(stage, "")
        print("この範囲はすべて通りました。" + nxt)
    else:
        print("上から順に 1 項目ずつ進めましょう。REPL (python3 mylisp.py) で同じ式を打って、手で描いた木と比べると原因が見つかります。")
    sys.stdout.flush()
    os._exit(0 if passed == total else 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
