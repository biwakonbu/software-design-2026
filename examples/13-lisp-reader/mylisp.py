"""自分の Lisp インタプリタ (第13回〜第15回で育てる1つのファイル)

使い方
    python3 mylisp.py                 # REPL (対話)。終わるときは Ctrl-D (Windows は Ctrl-Z → Enter)
    python3 mylisp.py program.lisp    # ファイルの式を順に実行
    python3 check.py --stage 13       # 第13回の範囲を自己チェック
    python3 check.py --stage 14       # 第14回の範囲を自己チェック
    python3 check.py --stage final    # 最終課題のチェック式

TODO の付いた関数を、番号の順に書き換えます。
    第13回: TODO 13-1 〜 13-4  (読む → 木にする → 四則を計算する)
    第14回: TODO 14-1 〜 14-6  (変数・print・比較・if・while)
    発展  : TODO 14-7, 14-8    (defun で関数を作って呼ぶ)

全体の流れ (第12回の部品がそのまま使われています)

    文字列 "(+ 1 (* 2 3))"
       │ tokenize   … 文字列を「トークンのリスト」に切る        (第12回: リスト)
       ▼
    ['(', '+', '1', '(', '*', '2', '3', ')', ')']
       │ parse      … 作りかけのリストをスタックに積んで木にする (第12回 Q1・Q2: スタック)
       ▼
    ['+', 1, ['*', 2, 3]]
       │ evaluate   … 子を先に計算してから親を計算する          (第12回 Q9: 木と再帰)
       ▼
    7

Python 3.12 以上、標準ライブラリだけを使います。関数の名前と引数は変えないでください。
"""
import sys


# ======================================================================
# 値の種類 (このまま使う)
# ======================================================================

class String(str):
    """Lisp の文字列 "..." を表す。記号 (変数名) の str と区別するための印。

    String("abc") は文字列、ただの "abc" は記号 (名前) として扱います。
    """


class Function:
    """defun で作った関数。名前・仮引数の名前のリスト・本体の式のリスト・定義した環境を持つ。"""

    def __init__(self, name, params, body, env):
        self.name = name
        self.params = params
        self.body = body
        self.env = env


class LispError(Exception):
    """Lisp プログラムの誤り。REPL はこれを捕まえて「エラー: ...」と表示し、続けます。"""


# ======================================================================
# 段階1 字句解析: 文字列 → トークンのリスト
# ======================================================================

def tokenize(text: str) -> list[str]:
    """TODO 13-1  文字列をトークンのリストに切り分ける。

    >>> tokenize("(+ 1 (* 2 3))")
    ['(', '+', '1', '(', '*', '2', '3', ')', ')']
    >>> tokenize('(print "Hello World!")')    # 文字列は " ごと 1 トークン
    ['(', 'print', '"Hello World!"', ')']
    >>> tokenize("(+ 1 2) ; ここはコメント")
    ['(', '+', '1', '2', ')']

    ルール (先頭から 1 文字ずつ見る。i を「今見ている位置」にして while で進める)
    - 空白 (スペース・タブ・改行) … 区切りなので捨てて、次へ進む
    - ( と )                       … その 1 文字で 1 トークン
    - ;                            … 行末 (改行) までコメントなので捨てる
    - "                            … 次の " までを、両端の " ごと 1 トークンにする
                                     閉じる " がなければ LispError を raise する
    - それ以外                     … 空白・かっこ・; ・" の直前までを 1 トークンにする

    ヒント: text.replace("(", " ( ").replace(")", " ) ").split() でも
    かっこと空白は切れます。ただし文字列 "a b" の中の空白まで切れてしまうので、
    最初はそれで始めて、文字列は後から対応してもかまいません。
    """
    # TODO 13-1: ここを書き換える
    raise NotImplementedError


def atom(token: str):
    """1 つのトークンを値にする (このまま使う)。

    '"abc"' → String('abc')    '12' → 12    '1.5' → 1.5    'x' → 'x' (記号)
    """
    if token.startswith('"'):
        return String(token[1:-1])
    try:
        return int(token)
    except ValueError:
        pass
    try:
        return float(token)
    except ValueError:
        return token


# ======================================================================
# 段階2 構文解析: トークンのリスト → 式 (木) のリスト
# ======================================================================

def parse(text: str) -> list:
    """TODO 13-2  文字列を読み、式 (入れ子のリスト = 木) を並べたリストを返す。

    >>> parse("(+ 1 2)")
    [['+', 1, 2]]
    >>> parse("(+ 1 (* 2 3))")
    [['+', 1, ['*', 2, 3]]]
    >>> parse("(setq x 1) (print x)")
    [['setq', 'x', 1], ['print', 'x']]
    >>> parse("42")
    [42]

    考え方 (第12回 Q2 のスタックと同じ)
        stack = [[]]       … 一番下は「全部の式を入れるリスト」
        トークンを tokenize(text) から 1 つずつ取り出して
        - "(" なら  stack.append([])          … 新しいリストを作り始める
        - ")" なら  done = stack.pop()        … 作りかけのリストが完成した
                    stack[-1].append(done)    … それを 1 つ外側のリストに入れる
        - それ以外  stack[-1].append(atom(token))  … 今作っているリストに入れる
        最後に stack[0] を返す

    誤りの扱い (どちらも LispError を raise する)
    - ")" が来たのに、作りかけのリストがない (len(stack) == 1)  … 閉じかっこが多い
    - 最後まで読んだのに len(stack) != 1                       … 開きかっこが閉じていない
    """
    # TODO 13-2: ここを書き換える
    raise NotImplementedError


# ======================================================================
# 環境: 変数表 (dict) と、外側の環境への矢印
# ======================================================================

class Env:
    """変数の名前 → 値 を覚える表。

    table  : この環境の dict
    parent : 外側の環境 (大域環境なら None)

    defun の関数を呼ぶと、呼ぶたびに新しい Env(関数を定義した環境) を作ります。
    名前を探すときは「自分の表 → parent の表 → そのまた parent ...」と外側へたどります。
    これは第12回でやった「矢印をたどる」連結リストと同じ形です。
    """

    def __init__(self, parent=None):
        self.table = {}
        self.parent = parent

    def lookup(self, name: str):
        """TODO 14-1  name の値を返す。なければ LispError("未定義の名前です: ...")。

        env = self から始めて、env が None になるまで
            name が env.table にあれば、その値を返す
            なければ env = env.parent で外側へ
        """
        # TODO 14-1: ここを書き換える
        raise NotImplementedError

    def set(self, name: str, value) -> None:
        """TODO 14-2  setq 用。name がすでにある一番近い表を書き換える。

        外側へたどっても見つからなければ、自分の表 (self.table) に新しく作る。
        defun を作らないうちは「self.table[name] = value」だけでも動きます。
        """
        # TODO 14-2: ここを書き換える
        raise NotImplementedError


def make_global_env() -> Env:
    """大域環境 (一番外側の変数表) を作る。"""
    return Env()


# ======================================================================
# 段階3 評価: 木を再帰でたどる
# ======================================================================

def is_true(value) -> bool:
    """nil (Python の None) だけが偽。0 も "" も真。"""
    return value is not None


def evaluate(expr, env: Env):
    """式 expr を環境 env の中で計算して値を返す (この関数は完成しています)。

    どの種類の式かを見分けて、担当の関数に回します。TODO は担当の関数の側にあります。
    """
    # --- 葉 (それ以上分けられない式) ---
    if isinstance(expr, String):                 # 文字列はそのまま値
        return expr
    if isinstance(expr, (int, float)):           # 数はそのまま値
        return expr
    if isinstance(expr, str):                    # 記号は名前。変数表から引く
        if expr == "nil":
            return None
        if expr == "t":
            return "t"
        return env.lookup(expr)                  # TODO 14-1

    # --- 枝 (演算子 引数...) ---
    if len(expr) == 0:
        return None                              # () は nil
    op = expr[0]
    args = expr[1:]

    # 特別な形: 引数を「先に全部計算する」とは限らないもの
    if op == "setq":
        return eval_setq(args, env)              # TODO 14-3
    if op == "if":
        return eval_if(args, env)                # TODO 14-5
    if op == "while":
        return eval_while(args, env)             # TODO 14-6
    if op == "defun":
        return eval_defun(args, env)             # TODO 14-7 (発展)

    # ふつうの形: 引数を先に全部計算してから、演算子を使う (帰りがけ順)
    values = evaluate_args(args, env)            # TODO 13-3
    if op in ("+", "-", "*", "/"):
        return arithmetic(op, values)            # TODO 13-4
    if op in ("<", ">", "=", "<=", ">="):
        return compare(op, values)               # TODO 14-4
    if op == "print":
        print(" ".join(display(v) for v in values))
        return None
    return call_function(op, values, env)        # TODO 14-8 (発展)


def evaluate_args(args: list, env: Env) -> list:
    """TODO 13-3  引数の式を、左から順に 1 つずつ evaluate した値のリストを返す。

    >>> evaluate_args([1, 2.5], env)
    [1, 2.5]
    >>> evaluate_args([['+', 1, 2], 4], env)     # 子が木なら、そこで再帰が起きる
    [3, 4]

    第12回 Q9 の  values = [evaluate(x) for x in expr[1:]]  と同じ。
    ただし今回は evaluate に env も渡す。
    """
    # TODO 13-3: ここを書き換える
    raise NotImplementedError


def arithmetic(op: str, values: list):
    """TODO 13-4  四則演算。values を左から順に op で計算する。

    >>> arithmetic("+", [1, 20, 300])
    321
    >>> arithmetic("-", [96, 20, 1, 1])        # ((96 - 20) - 1) - 1
    74
    >>> arithmetic("/", [10, 2, 2, 2])         # ((10 / 2) / 2) / 2
    1.25
    >>> arithmetic("/", [12, 3])               # 割り切れる整数どうしは整数のまま
    4

    ルール
    - 第12回 Q9 と同じく、result = values[0] から始めて残りを左から順に計算する
    - "/" は、整数どうしで割り切れるときは // (整数)、それ以外は / (小数)
          例: 12 と 3 → 4、 5 と 2 → 2.5
    - 次のときは LispError を raise する
          values が空 (引数が 0 個)
          数でない値がある (isinstance(v, (int, float)) でないもの)
          0 で割ろうとした
    """
    # TODO 13-4: ここを書き換える
    raise NotImplementedError


def compare(op: str, values: list):
    """TODO 14-4  比較。正しければ "t"、正しくなければ None (nil) を返す。

    >>> compare("<", [0, 10])
    't'
    >>> compare("<", [10, 0])            # 偽は None
    >>> compare("=", [3, 3])
    't'

    op は "<", ">", "=", "<=", ">=" のどれか。引数は 2 個と仮定してよい
    (余裕があれば 3 個以上: (< 1 2 3) は「1<2 かつ 2<3」)。
    """
    # TODO 14-4: ここを書き換える
    raise NotImplementedError


def eval_setq(args: list, env: Env):
    """TODO 14-3  (setq 名前 式)。式を計算して、名前に覚えさせ、その値を返す。

    >>> (setq amount 10)     → 10 を返す。以後 amount は 10
    >>> (setq x (+ 1 2))     → 3 を返す

    args は [名前, 式] の 2 つ。名前は計算しない (記号のまま)。
    式だけを evaluate して、env.set(名前, 値) で覚える。
    """
    # TODO 14-3: ここを書き換える
    raise NotImplementedError


def eval_if(args: list, env: Env):
    """TODO 14-5  (if 条件 真のときの式 偽のときの式)。

    >>> (if (< 0 amount) amount "0円です")

    1. 条件だけを先に evaluate する
    2. is_true(条件の値) なら 2 番目の式「だけ」を evaluate して返す
    3. そうでなければ 3 番目の式「だけ」を evaluate して返す (3 番目がなければ None)

    注意: 2 番目と 3 番目を両方とも計算してはいけません。
    (if (= x 0) 0 (/ 10 x)) で x が 0 のとき、(/ 10 x) を計算すると 0 で割ってしまいます。
    だから if は evaluate_args を使わない「特別な形」なのです。
    """
    # TODO 14-5: ここを書き換える
    raise NotImplementedError


def eval_while(args: list, env: Env):
    """TODO 14-6  (while 条件 本体の式1 本体の式2 ...)。None を返す。

    >>> (setq i 0)
    >>> (while (< i 5) (print i) (setq i (+ i 1)))     → 0 1 2 3 4 を表示

    条件を evaluate して真である間、本体の式を順に evaluate し続ける。
    条件は毎回計算し直す (本体で i が変わるので)。
    """
    # TODO 14-6: ここを書き換える
    raise NotImplementedError


def eval_defun(args: list, env: Env):
    """TODO 14-7 (発展)  (defun 名前 (仮引数...) 本体の式...)。関数を作って名前に覚えさせる。

    >>> (defun sum (a b c) (+ a b c))     → 名前 'sum' を返す
    >>> (sum 1 2 3)                       → 6

    args は [名前, [仮引数...], 本体の式, ...]。
    Function(名前, 仮引数のリスト, 本体の式のリスト, env) を作り、env.set(名前, 関数)。
    本体はここでは計算しない (呼ばれたときに計算する)。
    """
    # TODO 14-7: ここを書き換える
    raise NotImplementedError


def call_function(op, values: list, env: Env):
    """TODO 14-8 (発展)  defun で作った関数を呼ぶ。

    1. func = env.lookup(op)。Function でなければ LispError("関数ではありません: ...")
    2. 引数の個数が仮引数の個数と違えば LispError
    3. local = Env(func.env)  … 呼ぶたびに新しい変数表。外側は「関数を定義した環境」
    4. 仮引数の名前ごとに local.table[名前] = 値
    5. 本体の式を順に evaluate(式, local) し、最後の値を返す

    defun をまだ作らない段階では、次の 1 行だけにしておけば動きます。
        raise LispError(f"関数ではありません: {op}")
    """
    # TODO 14-8: ここを書き換える
    raise NotImplementedError


# ======================================================================
# 表示・実行・REPL (このまま使う)
# ======================================================================

def display(value) -> str:
    """print 用の表示。文字列は " を付けない。"""
    if isinstance(value, String):
        return str(value)
    return to_text(value)


def to_text(value) -> str:
    """REPL 用の表示。文字列は " を付ける。nil は nil。"""
    if value is None:
        return "nil"
    if isinstance(value, String):
        return f'"{value}"'
    if isinstance(value, Function):
        return f"<関数 {value.name}>"
    if isinstance(value, list):
        return "(" + " ".join(to_text(v) for v in value) + ")"
    return str(value)


def run(text: str, env: Env):
    """文字列の中の式を順に評価し、最後の値を返す。"""
    value = None
    for expr in parse(text):
        value = evaluate(expr, env)
    return value


def repl():
    """Read (読む) → Eval (計算する) → Print (表示する) → Loop (繰り返す)。"""
    env = make_global_env()
    buffer = ""
    while True:
        try:
            line = input("lisp> " if buffer == "" else "...   ")
        except EOFError:
            print()
            return
        buffer += line + "\n"
        if buffer.count("(") > buffer.count(")"):   # かっこが閉じるまで続きの行を読む
            continue
        try:
            for expr in parse(buffer):
                value = evaluate(expr, env)
                if value is not None:                # nil (None) は表示しない
                    print(to_text(value))
        except LispError as err:
            print(f"エラー: {err}")
        except NotImplementedError:
            print("エラー: まだ書いていない TODO の関数を通りました")
        except RecursionError:
            print("エラー: 再帰が深すぎます")
        buffer = ""


def main(argv):
    if not argv:
        repl()
        return 0
    with open(argv[0], encoding="utf-8") as f:
        text = f.read()
    try:
        run(text, make_global_env())
    except LispError as err:
        print(f"エラー: {err}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
