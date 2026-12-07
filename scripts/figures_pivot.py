"""第11〜15回(方針転換後)の解説図を SVG で生成する。

    python3 scripts/figures_pivot.py          # lectures/assets/figures-src/*.svg を書く
    node scripts/render-figures.mjs           # SVG を PNG (lectures/assets/illustrations/) にする

図の文字・数値は、各回のスライドと examples の例に合わせて手で決めている。
例を変えたら、ここも直して再生成すること。
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parents[1] / "lectures/assets/figures-src"
W, H = 1200, 600

NAVY = "#154b74"
TEAL = "#087d80"
ORANGE = "#a6561b"
INK = "#1f2a30"
GRAY = "#8a979e"
LIGHT = "#e7f0f4"
TEAL_L = "#e2f3f2"
ORANGE_L = "#fbeee2"
PAPER = "#fbfaf6"


class Svg:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=26, color=INK, weight=400, anchor="middle", mono=False):
        fam = "JetBrains Mono, Noto Sans JP" if mono else "Noto Sans JP"
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{color}" '
                 f'font-weight="{weight}" text-anchor="{anchor}" dominant-baseline="central">{escape(s)}</text>')

    def box(self, x, y, w, h, fill=LIGHT, stroke=NAVY, r=10, sw=2.5, dash=False):
        d = ' stroke-dasharray="8 6"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, x, y, r, fill=LIGHT, stroke=NAVY, sw=2.5):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, color=NAVY, sw=2.5, arrow=False, dash=False):
        m = ' marker-end="url(#arrow-' + color.strip("#") + ')"' if arrow else ""
        d = ' stroke-dasharray="8 6"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{m}{d}/>')

    def path(self, d, color=NAVY, sw=2.5, arrow=False, dash=False):
        m = ' marker-end="url(#arrow-' + color.strip("#") + ')"' if arrow else ""
        da = ' stroke-dasharray="8 6"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{m}{da}/>')

    def badge(self, x, y, s, color=ORANGE, r=17, size=20):
        self.circle(x, y, r, fill=color, stroke=color, sw=1)
        self.text(x, y, s, size=size, color="white", weight=700)

    def render(self):
        markers = "".join(
            f'<marker id="arrow-{c.strip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c in (NAVY, TEAL, ORANGE, GRAY, INK))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<defs>{markers}</defs><rect width="100%" height="100%" fill="{PAPER}"/>' + "".join(self.parts) + "</svg>\n")


def node(s, x, y, label, r=30, fill=LIGHT, stroke=NAVY, size=26, color=INK):
    s.circle(x, y, r, fill=fill, stroke=stroke)
    s.text(x, y, label, size=size, color=color, weight=700)


def edge(s, a, b, r=30, color=NAVY, arrow=False, sw=2.5):
    (x1, y1), (x2, y2) = a, b
    import math
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    s.line(x1 + ux * r, y1 + uy * r, x2 - ux * (r + (4 if arrow else 0)), y2 - uy * (r + (4 if arrow else 0)),
           color=color, arrow=arrow, sw=sw)


# ----------------------------------------------------------------------
# 第11回
# ----------------------------------------------------------------------

def fig_11_flow():
    s = Svg()
    s.text(600, 42, "第11回の一本の流れ：部品 → 形 → たどり方 → 言語", size=30, color=NAVY, weight=700)
    stations = [
        ("1", "データ構造", ["リスト", "スタック・キュー", "辞書"], NAVY, LIGHT),
        ("2", "木", ["根・葉・親・子", "Node と children", "再帰"], TEAL, TEAL_L),
        ("3", "探索", ["線形・二分探索", "DFS（スタック）", "BFS（キュー）"], ORANGE, ORANGE_L),
        ("4", "電卓", ["トークン（リスト）", "AST（二分木）", "子から計算"], NAVY, LIGHT),
        ("5", "Lisp", ["S式 = 木", "読取 = スタック", "評価 = 再帰"], TEAL, TEAL_L),
    ]
    x0, bw, gap = 40, 200, 30
    for i, (num, title, items, col, fill) in enumerate(stations):
        x = x0 + i * (bw + gap)
        s.box(x, 110, bw, 330, fill=fill, stroke=col)
        s.badge(x + 26, 145, num, color=col, r=15, size=18)
        s.text(x + bw / 2 + 14, 145, title, size=27 if len(title) > 3 else 30, color=col, weight=700)
        for j, it in enumerate(items):
            s.text(x + bw / 2, 225 + j * 62, it, size=22)
        if i < len(stations) - 1:
            s.line(x + bw + 3, 275, x + bw + gap - 3, 275, color=GRAY, sw=4, arrow=True)
    s.box(40, 475, 1120, 90, fill="white", stroke=GRAY, sw=1.5)
    s.text(600, 505, "前の駅の部品が、次の駅でそのまま使われる", size=24, color=INK, weight=700)
    s.text(600, 542, "例：探索で使ったスタックが Lisp の読取に、木の再帰が電卓と Lisp の計算になる", size=21, color=INK)
    return s


TREE11 = {  # 第11回の例の木 (第12回とは別の木)
    "A": (600, 110), "B": (360, 240), "C": (840, 240),
    "D": (240, 370), "E": (480, 370), "F": (840, 370),
    "G": (480, 500), "H": (960, 500), "I": (720, 500),
}
TREE11_EDGES = [("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("C", "F"), ("E", "G"), ("F", "I"), ("F", "H")]


def fig_11_tree_terms():
    s = Svg()
    # 部分木の囲み
    s.box(190, 195, 385, 355, fill="none", stroke=TEAL, dash=True, sw=2)
    s.text(365, 575, "B とその下：部分木（これも木）", size=21, color=TEAL, weight=700)
    for a, b in TREE11_EDGES:
        edge(s, TREE11[a], TREE11[b], arrow=True)
    for k, (x, y) in TREE11.items():
        fill = ORANGE_L if k in ("D", "G", "I", "H") else LIGHT
        stroke = ORANGE if k in ("D", "G", "I", "H") else NAVY
        node(s, x, y, k, fill=fill, stroke=stroke)
    s.text(690, 75, "根（root）：親がいない", size=22, color=NAVY, weight=700, anchor="start")
    s.text(1185, 575, "葉（leaf）＝子がいない：D・G・I・H", size=21, color=ORANGE, weight=700, anchor="end")
    # 親子
    s.text(905, 300, "C は F の親", size=21, color=INK, anchor="start")
    s.text(905, 330, "F は C の子", size=21, color=INK, anchor="start")
    # 深さ・高さの物差し
    s.line(150, 110, 150, 500, color=GRAY, sw=2)
    for i, y in enumerate((110, 240, 370, 500)):
        s.line(140, y, 160, y, color=GRAY, sw=2)
        s.text(132, y, f"深さ {i}", size=20, color=GRAY, anchor="end")
    s.text(20, 62, "高さ 3（A→B→E→G）", size=21, color=NAVY, weight=700, anchor="start")
    s.text(600, 30, "深さ・高さは「辺の数」で数える（頂点の数ではない）", size=22, color=NAVY, weight=700)
    return s


def fig_11_dfs_bfs():
    s = Svg()
    small = {"A": (0, 0), "B": (-120, 110), "C": (120, 110), "D": (-180, 220), "E": (-60, 220), "F": (120, 220),
             "G": (-60, 330)}
    edges = [("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("C", "F"), ("E", "G")]
    dfs = ["A", "B", "D", "E", "G", "C", "F"]
    bfs = ["A", "B", "C", "D", "E", "F", "G"]
    for cx, order, title, col, sub in ((300, dfs, "深さ優先（DFS）", TEAL, "行けるところまで行き、戻る：スタック／再帰"),
                                      (900, bfs, "幅優先（BFS）", ORANGE, "近い順に横へ広がる：キュー")):
        s.text(cx, 40, title, size=30, color=col, weight=700)
        s.text(cx, 80, sub, size=20, color=INK)
        pos = {k: (cx + x, 150 + y) for k, (x, y) in small.items()}
        if col == ORANGE:
            for i, y in enumerate((150, 260, 370, 480)):
                s.box(cx - 270, y - 38, 540, 76, fill=ORANGE_L if i % 2 == 0 else "#fdf6ef", stroke="none", r=8, sw=0)
                s.text(cx + 250, y, f"距離{i}", size=18, color=ORANGE, anchor="end")
        for a, b in edges:
            edge(s, pos[a], pos[b], r=28)
        for k, (x, y) in pos.items():
            node(s, x, y, k, r=28, size=24)
            s.badge(x + 28, y - 26, str(order.index(k) + 1), color=col, r=14, size=16)
        s.text(cx, 560, "訪問順：" + " → ".join(order), size=22, color=col, weight=700, mono=True)
    s.line(600, 110, 600, 520, color=GRAY, sw=1.5, dash=True)
    return s


# ----------------------------------------------------------------------
# 第12回
# ----------------------------------------------------------------------

def fig_12_stack_queue():
    s = Svg()
    # スタック
    s.text(300, 40, "スタック：最後に入れたものから出る", size=27, color=TEAL, weight=700)
    for i, v in enumerate(["1", "2", "3"]):
        y = 430 - i * 80
        s.box(200, y, 200, 64, fill=TEAL_L, stroke=TEAL)
        s.text(300, y + 32, v, size=30, weight=700, mono=True)
    s.path("M 440 320 C 500 300, 500 220, 430 200", color=TEAL, arrow=True)
    s.text(510, 250, "append", size=22, color=TEAL, anchor="start", mono=True)
    s.path("M 330 255 C 360 160, 420 120, 470 110", color=ORANGE, arrow=True)
    s.text(480, 110, "pop() → 3", size=22, color=ORANGE, anchor="start", mono=True)
    s.text(300, 530, "一番上（右端）だけを出し入れする", size=21)
    s.text(300, 565, "stack.append(x) / stack.pop()", size=20, mono=True, color=INK)
    s.line(600, 60, 600, 570, color=GRAY, sw=1.5, dash=True)
    # キュー
    s.text(900, 40, "キュー：最初に入れたものから出る", size=27, color=ORANGE, weight=700)
    for i, v in enumerate(["1", "2", "3"]):
        x = 760 + i * 95
        s.box(x, 260, 80, 80, fill=ORANGE_L, stroke=ORANGE)
        s.text(x + 40, 300, v, size=30, weight=700, mono=True)
    s.line(760, 300, 660, 300, color=ORANGE, arrow=True)
    s.text(705, 360, "popleft()", size=20, color=ORANGE, mono=True)
    s.text(705, 392, "→ 1", size=20, color=ORANGE, mono=True)
    s.line(1150, 300, 1055, 300, color=TEAL, arrow=True)
    s.text(1100, 360, "append", size=20, color=TEAL, mono=True)
    s.text(705, 220, "先頭", size=22, weight=700)
    s.text(1000, 220, "最後尾", size=22, weight=700)
    s.text(900, 530, "前から出して、後ろに並ぶ（レジの列）", size=21)
    s.text(900, 565, "queue.append(x) / queue.popleft()", size=20, mono=True)
    return s


def fig_12_recursion_count():
    s = Svg()
    s.text(600, 36, "再帰で数える：下へ頼み、上へ答えを返す", size=28, color=NAVY, weight=700)
    pos = {"docs": (600, 130), "a.txt": (380, 300), "img": (820, 300), "b.png": (820, 470)}
    for a, b in (("docs", "a.txt"), ("docs", "img"), ("img", "b.png")):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        s.line(x1, y1 + 32, x2, y2 - 32, color=NAVY)
    for k, (x, y) in pos.items():
        s.box(x - 80, y - 32, 160, 64, fill=LIGHT, stroke=NAVY)
        s.text(x, y, k, size=24, weight=700, mono=True)
    # 戻り値の矢印 (子から親へ)
    s.path("M 330 268 C 300 200, 420 140, 515 128", color=ORANGE, arrow=True)
    s.text(300, 175, "1 を返す", size=22, color=ORANGE, weight=700)
    s.path("M 905 470 C 960 430, 960 350, 908 318", color=ORANGE, arrow=True)
    s.text(1000, 400, "1 を返す", size=22, color=ORANGE, weight=700)
    s.path("M 880 268 C 880 200, 800 150, 688 138", color=ORANGE, arrow=True)
    s.text(985, 215, "1 + 1 = 2 を返す", size=22, color=ORANGE, weight=700)
    s.text(700, 92, "docs は 1 + 1 + 2 = 4 を返す", size=22, color=ORANGE, weight=700, anchor="start")
    s.text(140, 470, "葉は子がいないので 1（止まる条件）", size=21, anchor="start")
    s.text(140, 520, "自分の 1 個 ＋ 子の答えの合計", size=21, anchor="start")
    s.text(140, 570, "下へ：同じ質問を子に頼む　上へ：答えを足して返す", size=21, anchor="start", color=NAVY, weight=700)
    return s


# ----------------------------------------------------------------------
# 第13回
# ----------------------------------------------------------------------

def fig_13_parse_stack():
    s = Svg(1200, 400)
    s.text(600, 30, "(+ 1 (* 2 3)) を読む：スタックの一番上が「今作っているリスト」", size=26, color=NAVY, weight=700)
    steps = [
        ("最初", ["[ ]"]),
        ("( を読んだ", ["[ ]", "[ ]"]),
        ("+ 1 を読んだ", ["[ ]", "[+, 1]"]),
        ("( * 2 3", ["[ ]", "[+, 1]", "[*, 2, 3]"]),
        (") で閉じた", ["[ ]", "[+,1,[*,2,3]]"]),
        (") で閉じた", ["[[+,1,[*,2,3]]]"]),
    ]
    cw = 194
    for i, (label, stack) in enumerate(steps):
        x = 6 + i * (cw + 4)
        s.text(x + cw / 2, 78, label, size=21, weight=700, color=ORANGE if ")" in label else TEAL)
        for j, item in enumerate(stack):
            y = 276 - j * 80
            top = j == len(stack) - 1
            s.box(x + 4, y, cw - 8, 66, fill=ORANGE_L if top else LIGHT, stroke=ORANGE if top else NAVY, sw=2.5 if top else 1.8)
            size = 21 if len(item) < 12 else 16
            s.text(x + cw / 2, y + 33, item, size=size, mono=True, weight=700 if top else 400)
        s.line(x + 4, 350, x + cw - 4, 350, color=GRAY, sw=3)
    s.text(600, 380, "( で新しいリストを積む　/　) で一番上を取り出し、1つ下のリストに入れる", size=21, color=INK, weight=700)
    return s


def fig_13_eval_postorder():
    s = Svg()
    s.text(600, 34, "評価は「子が先、親が後」：(+ 1 (* 2 3)) → 7", size=28, color=NAVY, weight=700)
    pos = {"+": (600, 140), "1": (380, 290), "*": (820, 290), "2": (700, 450), "3": (940, 450)}
    for a, b in (("+", "1"), ("+", "*"), ("*", "2"), ("*", "3")):
        edge(s, pos[a], pos[b], r=36)
    order = {"1": ("1", "値 1"), "2": ("2", "値 2"), "3": ("3", "値 3"), "*": ("4", "2 × 3 = 6"), "+": ("5", "1 + 6 = 7")}
    for k, (x, y) in pos.items():
        leaf = k in "123"
        node(s, x, y, k, r=36, fill=LIGHT if leaf else ORANGE_L, stroke=NAVY if leaf else ORANGE, size=30)
        n, v = order[k]
        s.badge(x - 44, y - 38, n, color=TEAL, r=16, size=18)
        if leaf:
            s.text(x, y + 60, v, size=22, color=INK, weight=700)
        else:
            s.text(x + 52, y + 2, v, size=23, color=ORANGE, weight=700, anchor="start")
    s.box(40, 460, 420, 120, fill="white", stroke=GRAY, sw=1.5)
    s.text(250, 490, "evaluate(['+', 1, ['*', 2, 3]])", size=19, mono=True)
    s.text(250, 525, "→ 子を evaluate_args で先に計算", size=20)
    s.text(250, 556, "→ そろったら arithmetic で親を計算", size=20)
    return s


# ----------------------------------------------------------------------
# 第14回
# ----------------------------------------------------------------------

def fig_14_env_chain():
    s = Svg()
    s.text(600, 34, "(fact 2) を呼んだとき：呼ぶたびに新しい変数表、外側は定義した環境", size=25, color=NAVY, weight=700)
    # 大域
    s.box(420, 80, 360, 120, fill=LIGHT, stroke=NAVY)
    s.text(600, 105, "大域環境 G", size=24, color=NAVY, weight=700)
    s.text(600, 145, "fact → <関数 fact>", size=21, mono=True)
    s.text(600, 178, "parent: なし", size=19, color=GRAY)
    frames = [("(fact 2)", "n → 2", 150), ("(fact 1)", "n → 1", 470), ("(fact 0)", "n → 0", 790)]
    for title, binding, x in frames:
        s.box(x, 330, 260, 120, fill=TEAL_L, stroke=TEAL)
        s.text(x + 130, 355, f"{title} の表", size=21, color=TEAL, weight=700)
        s.text(x + 130, 395, binding, size=22, mono=True)
        s.text(x + 130, 428, "parent: G", size=19, color=GRAY)
        s.path(f"M {x + 130} 330 C {x + 130} 270, 600 260, 600 204", color=TEAL, arrow=True)
    s.text(1060, 270, "parent＝外側への矢印", size=19, color=TEAL, weight=700)
    s.box(60, 480, 1080, 100, fill="white", stroke=GRAY, sw=1.5)
    s.text(600, 510, "n を探す：自分の表にある → それを使う（3つの n は別々）", size=21)
    s.text(600, 548, "fact を探す：自分の表にない → parent をたどって G で見つかる", size=21)
    return s


def fig_14_if_branch():
    s = Svg()
    s.text(600, 36, "if は選んだ方「だけ」を計算する特別な形", size=28, color=NAVY, weight=700)
    s.text(600, 92, "(setq x 0)  (if (= x 0) 0 (/ 10 x))", size=26, mono=True, weight=700)
    s.box(470, 140, 260, 80, fill=LIGHT, stroke=NAVY)
    s.text(600, 165, "① 条件だけ計算", size=21, color=NAVY, weight=700)
    s.text(600, 198, "(= x 0) → t", size=21, mono=True)
    s.line(540, 220, 330, 320, color=TEAL, arrow=True, sw=3.5)
    s.line(660, 220, 870, 320, color=GRAY, arrow=True, dash=True)
    s.text(380, 255, "真なので", size=21, color=TEAL, weight=700)
    s.box(180, 320, 300, 120, fill=TEAL_L, stroke=TEAL)
    s.text(330, 352, "② こちらだけ計算", size=22, color=TEAL, weight=700)
    s.text(330, 400, "0 → 結果は 0", size=24, mono=True)
    s.box(720, 320, 300, 120, fill="#f1f1f1", stroke=GRAY, dash=True)
    s.text(870, 352, "計算しない", size=22, color=GRAY, weight=700)
    s.text(870, 400, "(/ 10 x)", size=24, mono=True, color=GRAY)
    s.text(870, 470, "計算すると 0 で割るエラー", size=20, color=ORANGE)
    s.box(60, 500, 1080, 80, fill="white", stroke=GRAY, sw=1.5)
    s.text(600, 525, "ふつうの関数は引数を全部先に計算する（evaluate_args）", size=21)
    s.text(600, 558, "if・setq・while・defun は先に全部計算しない ＝「特別な形」", size=21, weight=700, color=NAVY)
    return s


# ----------------------------------------------------------------------
# 第15回
# ----------------------------------------------------------------------

def fig_15_map():
    s = Svg()
    s.text(600, 34, "インタプリタは、データ構造の組み合わせ", size=30, color=NAVY, weight=700)
    stages = [
        ("文字列", '"(+ 1 2)"', "", NAVY, LIGHT),
        ("tokenize", "トークン", "リスト（配列）", TEAL, TEAL_L),
        ("parse", "入れ子のリスト", "スタック → 木", ORANGE, ORANGE_L),
        ("evaluate", "値", "再帰（呼出しスタック）", NAVY, LIGHT),
        ("print", "表示", "REPL のループ", TEAL, TEAL_L),
    ]
    bw, gap, x0 = 205, 33, 22
    for i, (title, data, ds, col, fill) in enumerate(stages):
        x = x0 + i * (bw + gap)
        s.box(x, 90, bw, 190, fill=fill, stroke=col)
        s.text(x + bw / 2, 125, title, size=25, color=col, weight=700, mono=title != "文字列")
        s.text(x + bw / 2, 180, data, size=21, mono=i == 0)
        if ds:
            s.text(x + bw / 2, 240, ds, size=17, color=col, weight=700)
        if i < len(stages) - 1:
            s.line(x + bw + 3, 185, x + bw + gap - 3, 185, color=GRAY, sw=4, arrow=True)
    s.path("M 1110 280 C 1110 330, 1110 330, 1060 330 L 140 330 C 110 330, 110 320, 110 285", color=GRAY, arrow=True, dash=True)
    s.text(600, 350, "Loop：次の入力へ", size=19, color=GRAY)
    s.box(330, 400, 540, 170, fill="white", stroke=NAVY)
    s.text(600, 430, "Env（変数表）", size=24, color=NAVY, weight=700)
    s.text(600, 475, "辞書：名前 → 値", size=22)
    s.text(600, 515, "parent の矢印：外側の表へ（連結リスト）", size=21)
    s.text(600, 550, "関数呼出しのたびに新しい表ができる", size=20, color=GRAY)
    s.line(760, 400, 838, 282, color=NAVY, dash=True)
    s.text(130, 470, "第04〜05回", size=20, color=GRAY)
    s.text(130, 500, "第11〜12回", size=20, color=GRAY)
    s.text(130, 530, "で作った部品", size=20, color=GRAY)
    s.text(1070, 470, "第13〜14回", size=20, color=GRAY)
    s.text(1070, 500, "でつないだ", size=20, color=GRAY)
    return s


FIGURES = {
    "11-flow-map": fig_11_flow,
    "11-tree-terms": fig_11_tree_terms,
    "11-dfs-vs-bfs": fig_11_dfs_bfs,
    "12-stack-vs-queue": fig_12_stack_queue,
    "12-recursion-count": fig_12_recursion_count,
    "13-parse-stack": fig_13_parse_stack,
    "13-eval-postorder": fig_13_eval_postorder,
    "14-env-chain": fig_14_env_chain,
    "14-if-one-branch": fig_14_if_branch,
    "15-interpreter-map": fig_15_map,
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in FIGURES.items():
        (OUT / f"{name}.svg").write_text(make().render(), encoding="utf-8")
        print(f"wrote {name}.svg")


if __name__ == "__main__":
    main()
