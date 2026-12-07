# 第08回: 電卓を言語として実装する

Python 3.12 以上と標準ライブラリだけを使います。Python の利用とこの電卓の文法は、教材の設計上の選択です。完成参照（reference）は calculator.py、演習用の開始コード（starter）は starter.py です。

    python3 examples/08-calculator/calculator.py --eval '2 + 3 * (4 - 1)'
    python3 examples/08-calculator/starter.py

最初のコマンドの期待値は 11 です。先頭が - の式は --eval='-3*2' のように = でつなぎます。--eval '-3*2' は Python 3.13 までは CLI の引数エラー（終了コード 2）です。どの版でも = でつなげば確実です。starter は 2 + 3 * 4 の AST と値を表示します。

tokenize → parse → AST → evaluate の段階を分けています。

文法と結合: 文法は expression = term ((+ | -) term)*、term = factor ((* | /) factor)*、factor = number | (+ | -) factor | (expression) です。乗除は加減より優先され、同じ優先順位では左結合です。括弧と単項符号も扱います。

数値: 数字は ASCII の 0–9 に限ります。整数・小数表記を読み、指数表記や非 ASCII の数字は対象外です。

段階ごとの失敗:

- 不正文字は、tokenize が検出する字句エラーです。
- 空入力、括弧不一致、余剰トークンは、parse が検出する構文エラーです。
- 0 除算は、構文解析に成功した AST を evaluate するときに検出する意味上のエラーです。

数値は float なので丸め誤差があります。変数・関数・文字列・べき乗は対象外です。Python の eval / exec は使わず、自分で定義した AST の演算だけを評価します。

演習: starter の AST の根がなぜ Binary(+) か説明し、10 - 3 - 2 の左結合を AST で確認してください。その後に % を加える場合は、字句・構文・評価の変更点を先に列挙してください。

starter.py 自体には未実装の TODO はありません。作業の進め方は次のどちらかです。

- 実装コース: 自分の tokenizer/parser/evaluator を作ります。
- 拡張コース: calculator.py の tokenize・Parser・evaluate はそのまま利用し、自分の検査・表示・テストを追加します。作業用に別フォルダへコピーする場合は、starter.py が calculator.py を import するので、2つのファイルを同じフォルダに置きます。

どちらのコースでも、同じ入出力とエラー段階を説明してください。完成 reference と、提出する実装・拡張を区別してください。

検証: ルートで python3 -m unittest discover -s tests -p 'test_languages.py' -v。
