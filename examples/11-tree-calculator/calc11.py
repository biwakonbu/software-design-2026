"""第11回「木と探索からLispへ」第4部の電卓（木とスタックで計算する）。

文字列 → トークンのリスト → 木（AST）→ 値、の 3 段階を、小さなコードで確かめる。
eval() や exec() は使わない。木を自分の関数でたどって計算する。

使い方:
    python3 calc11.py "1 + 2 * 3"
    python3 calc11.py --tree --trace --stack "1 + 2 * 3"
    python3 calc11.py "値段 = 120" "合計 = 値段 * 3" "合計 + 10"
"""
from __future__ import annotations

import argparse
import sys
import unicodedata
from dataclasses import dataclass

# 演算子の優先度。数が大きいほど強い（先にまとめる）。
# 新しい演算子を足すときは、ここと calculate() の 2 か所を直す。
PRIORITY = {"+": 1, "-": 1, "*": 2, "/": 2}

class CalcError(Exception):
    """利用者に見せるエラー。メッセージは日本語で書く。"""

@dataclass
class Node:
    """二分木の頂点。演算子 1 つと、左の子・右の子を持つ。
    葉（子がない頂点）は Node を使わず、数（int / float）か名前（str）のまま置く。"""
    op: str
    left: object
    right: object

# ---------------------------------------------------------------- 1. 字句解析
def tokenize(text: str) -> list[str]:
    """文字列を、トークン（意味のある最小の区切り）のリストにする。
    例: "12 + 値段" → ["12", "+", "値段"]"""
    # 全角の「１２＋（）＝」を半角にそろえる。日本語入力のまま打っても動くように。
    text = unicodedata.normalize("NFKC", text)
    tokens = []
    i = 0
    while i < len(text):  # 前から 1 文字ずつ読む
        ch = text[i]
        if ch.isspace():  # 空白は区切りなので捨てる
            i += 1
        elif ch.isdigit():  # 数: 数字と小数点が続くかぎり読む
            start = i
            while i < len(text) and (text[i].isdigit() or text[i] == "."):
                i += 1
            tokens.append(text[start:i])
        elif ch.isalpha() or ch == "_":  # 名前: 値段・合計・x など
            start = i
            while i < len(text) and (text[i].isalnum() or text[i] == "_"):
                i += 1
            tokens.append(text[start:i])
        elif ch in PRIORITY or ch in "()=":  # 演算子とかっこは 1 文字で 1 トークン
            tokens.append(ch)
            i += 1
        else:
            raise CalcError(f"{i + 1} 文字目の {ch!r} は使えない文字です")
    return tokens

def is_name(token: str) -> bool:
    return token[0].isalpha() or token[0] == "_"

# ---------------------------------------------------------------- 2. 構文解析
def parse(tokens: list[str]) -> object:
    """トークンのリストから木を作る。最後まで使い切れなければエラー。"""
    if not tokens:
        raise CalcError("式が空です")
    root, pos = parse_expr(tokens, 0)
    if pos < len(tokens):
        raise CalcError(f"{pos + 1} 番目のトークン {tokens[pos]!r} が余っています")
    return root

def parse_expr(tokens: list[str], pos: int) -> tuple[object, int]:
    """「項 演算子 項 演算子 項 ...」を左から読み、木を育てる。

    授業の「入れ替え」と同じ考え方:
      - 新しい演算子が根の演算子より強い（* が + の後に来た）なら、
        根の右の子を取り外し、新しい頂点の左の子にして、根の右へ戻す。
        こうすると強い演算子ほど木の深いところ（先に計算される場所）に入る。
      - そうでなければ、今の木全体を左の子にして、新しい根を作る（左結合）。
    """
    root, pos, protected = parse_atom(tokens, pos)
    while pos < len(tokens) and tokens[pos] in PRIORITY:
        op = tokens[pos]
        right, pos, _ = parse_atom(tokens, pos + 1)
        # かっこで囲んだ木（protected）は、ひとかたまりなので入れ替えない
        if isinstance(root, Node) and not protected and PRIORITY[op] > PRIORITY[root.op]:
            root.right = Node(op, root.right, right)  # 入れ替え
        else:
            root = Node(op, root, right)  # 今の木を左の子にする
        protected = False
    return root, pos

def parse_atom(tokens: list[str], pos: int) -> tuple[object, int, bool]:
    """数・名前・かっこ 1 組を読む。3 つ目の戻り値は「かっこで囲んだか」。"""
    if pos >= len(tokens):
        raise CalcError("式が途中で終わっています（演算子の右に数がありません）")
    token = tokens[pos]
    if token[0].isdigit():
        if token.count(".") > 1:
            raise CalcError(f"{token!r} は数として読めません")
        return (float(token) if "." in token else int(token)), pos + 1, False
    if is_name(token):
        return token, pos + 1, False  # 名前の葉。値は計算するときに変数表で引く
    if token == "(":
        inner, pos = parse_expr(tokens, pos + 1)  # かっこの中は、まるごと 1 つの式
        if pos >= len(tokens) or tokens[pos] != ")":
            raise CalcError("「(」に対応する「)」がありません")
        return inner, pos + 1, True
    hint = "（マイナスの数は 0 - 5 のように書きます）" if token == "-" else ""
    raise CalcError(f"{pos + 1} 番目のトークン {token!r} の位置には、数か名前か「(」が必要です{hint}")

# ---------------------------------------------------------------- 3. 意味解析（計算）
def tidy(value):
    """6 / 2 の 3.0 を 3 と表示するため、整数になる小数は int に戻す。"""
    return int(value) if isinstance(value, float) and value.is_integer() else value

def apply(op: str, left, right):
    return tidy(calculate(op, left, right))  # 結果の表示をそろえる

def calculate(op: str, left, right):
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    if op == "/":
        if right == 0:
            raise CalcError("0 で割ることはできません")
        return left / right
    raise CalcError(f"演算子 {op!r} の計算方法がありません")

def evaluate(node, env: dict, steps: list | None = None, depth: int = 0):
    """木の値を求める。子を先に計算し、最後に自分を計算する（帰りがけ順）。

    steps にリストを渡すと、計算し終えた順に (深さ, 頂点, 値) を記録する。
    """
    if isinstance(node, Node):
        # 自分の演算をする前に、左右の子の値が必要。だから先に子へ同じ質問をする（再帰）
        left = evaluate(node.left, env, steps, depth + 1)
        right = evaluate(node.right, env, steps, depth + 1)
        value = apply(node.op, left, right)
    elif isinstance(node, str):  # 名前の葉: 変数表（dict）をキーで引く
        if node not in env:
            known = "、".join(env) or "なし"
            raise CalcError(f"「{node}」は変数表にありません。先に「{node} = 式」で定義してください"
                            f"（今ある名前: {known}）")
        value = env[node]
    else:  # 数の葉: そのまま値
        value = node
    if steps is not None:
        steps.append((depth, node, value))
    return value

def split_statement(tokens: list[str]) -> tuple[str | None, list[str]]:
    """「名前 = 式」なら (名前, 式のトークン) に分ける。ただの式なら (None, 全部)。"""
    if len(tokens) >= 2 and tokens[1] == "=" and is_name(tokens[0]):
        return tokens[0], tokens[2:]
    return None, tokens

def run_line(line: str, env: dict, steps: list | None = None):
    """1 行を実行する。「名前 = 式」なら変数表に書き込み、それ以外は式の値を返す。"""
    name, expr = split_statement(tokenize(line))
    value = evaluate(parse(expr), env, steps)
    if name is not None:
        env[name] = value  # 名前 → 値 を辞書に保存する
    return name, value

# ---------------------------------------------------------------- 表示
def to_text(node) -> str:
    """部分木を 1 行の式に戻す。子が木なら、かっこで囲んで形をはっきりさせる。"""
    if not isinstance(node, Node):
        return str(node)
    wrap = lambda child: f"({to_text(child)})" if isinstance(child, Node) else str(child)
    return f"{wrap(node.left)} {node.op} {wrap(node.right)}"

def tree_lines(node, prefix: str = "") -> list[str]:
    """木を横向きの絵にする。上の枝が左の子、下の枝が右の子。"""
    if not isinstance(node, Node):
        return [str(node)]
    lines = [node.op]
    for child, last in ((node.left, False), (node.right, True)):
        sub = tree_lines(child, prefix + ("    " if last else "│   "))
        lines.append(prefix + ("└── " if last else "├── ") + sub[0])
        lines.extend(sub[1:])
    return lines

def pad(text: str, width: int) -> str:
    """表の列をそろえる。全角文字（値段など）は画面で 2 文字分の幅になるので 2 と数える。"""
    used = sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)
    return text + " " * max(width - used, 1)

def postorder(node) -> list:
    """帰りがけ順（子が先、親が後）に頂点を並べる。"""
    if not isinstance(node, Node):
        return [node]
    return postorder(node.left) + postorder(node.right) + [node.op]

def stack_rows(node, env: dict) -> list[str]:
    """再帰を使わず、スタック 1 本で同じ計算をする。授業の「計算スタック」と同じ動き。"""
    stack, rows = [], []
    for item in postorder(node):
        if item in PRIORITY:  # 演算子: 上から 2 つ取り出して計算し、結果を積む
            right = stack.pop()
            left = stack.pop()
            stack.append(apply(item, left, right))
            note = f"{left} と {right} を取り出し、{stack[-1]} を積む"
        else:  # 数か名前: 値を積む
            stack.append(evaluate(item, env))
            note = "積む" if not isinstance(item, str) else f"変数表で引いた {stack[-1]} を積む"
        rows.append(f"{pad(str(item), 8)}{pad(str(stack), 16)}{note}")
    return rows

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="木とスタックで計算する電卓（第11回 第4部）")
    ap.add_argument("lines", nargs="*", help="1 行ずつ実行する式。省略すると標準入力から読む")
    ap.add_argument("--tree", action="store_true", help="木の形を表示する")
    ap.add_argument("--trace", action="store_true", help="再帰で計算した順番を表示する")
    ap.add_argument("--stack", action="store_true", help="スタックで計算した様子を表示する")
    args = ap.parse_args(argv)
    lines = args.lines or [line for line in sys.stdin.read().splitlines() if line.strip()]
    env: dict = {}  # 変数表。名前 → 値
    for line in lines:
        try:
            _, expr = split_statement(tokenize(line))
            if args.tree:
                print("\n".join(tree_lines(parse(expr))))
            if args.stack:
                print("読んだ  スタック        操作")
                print("\n".join(stack_rows(parse(expr), env)))
            steps = []
            name, value = run_line(line, env, steps)
        except CalcError as error:
            sys.stdout.flush()  # それまでの出力を先に出してから、エラーを出す
            print(f"エラー: {error}", file=sys.stderr)
            return 1
        if args.trace:
            print("順番  値      計算した部分木（字下げ = 木の深さ）")
            for n, (depth, node, v) in enumerate(steps, 1):
                print(f"{pad(str(n), 6)}{pad(str(v), 8)}{'  ' * depth}{to_text(node)}")
        if name is None:
            print(value)
        else:
            print(f"{name} = {value}    変数表: {env}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
