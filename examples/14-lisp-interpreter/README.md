# 第14回：Lispを作る2 変数・print・if・while（確かめ用プログラム）

第14回は、新しいコードを配りません。第13回でコピーした自分の `mylisp` フォルダの `mylisp.py` に、TODO 14-1〜14-6（発展は 14-7・14-8）を書き足します。このフォルダには、書いた機能を確かめるための小さな Lisp プログラムだけが入っています。

課題文は [exercises/14.md](../../exercises/14.md)、スライドは [lectures/14.md](../../lectures/14.md) にあります。

## 入っているもの

| ファイル | 確かめる TODO | 内容 |
| --- | --- | --- |
| `programs/01-variables-print.lisp` | 14-1〜14-3 と print | `setq` で値を覚え、計算し、print で表示する |
| `programs/02-if-amount.lisp` | 14-4・14-5 | 金額で分岐する。選ばれない方は計算しないことを確かめる |
| `programs/03-while-loop.lisp` | 14-6 | カウントダウンと、1 から 5 までの合計 |
| `programs/04-defun-fact.lisp` | 発展 14-7・14-8 | 関数定義、再帰の階乗、仮引数と外の変数の区別 |

各ファイルの先頭のコメントに「期待される出力」が書いてあります。

## 使い方

リポジトリのルートに、第13回で作った `mylisp` フォルダがある前提です。

```sh
cd mylisp
cp -r ../examples/14-lisp-interpreter/programs .
python3 check.py --stage 14
python3 mylisp.py programs/01-variables-print.lisp
```

2 行目で、プログラムを自分のフォルダにコピーします。3 行目の自己チェックで OK が増えたら、4 行目のようにプログラムを実行し、出力をコメントの「期待される出力」と 1 行ずつ見比べます。

Windows で `python3` が見つからない場合は、`python` または `py` に置き換えてください。

## ファイル実行で見えるもの

`python3 mylisp.py ファイル名` で実行したときは、REPL と違って式の値は表示されません。見えるのは `print` の出力だけです。そのため、プログラムでは確かめたい値を `(print ...)` で囲んでいます。

| 書いた式 | REPL（`python3 mylisp.py`）での表示 | ファイル実行での表示 |
| --- | --- | --- |
| `(setq x 3)` | `3` | 何も出ない |
| `(print x)` | `3` | `3` |
| `(< 2 1)` | 何も出ない（nil） | 何も出ない |
| `"0円です"` | `"0円です"` | 何も出ない |
| `(print "0円です")` | `0円です` | `0円です` |

ファイル実行は、最初のエラーで止まります。まだ書いていない TODO を通ると、Python のエラー表示（`NotImplementedError`）が出て止まります。

## 出力が違ったとき

1. 違った行の式を、REPL（`python3 mylisp.py`）で 1 つずつ打ちます。
2. 第14回のスライドと同じ形で、変数表と、`while` の 1 周ごとの値を表に書きます。
3. 表と REPL の結果が分かれた場所が、直すべき TODO です。
