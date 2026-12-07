# 授業スライドの図解

2026-10-06の第二次改訂で、第02〜15回の授業スライドに新しい説明図を26枚追加しました。第08回の詳細は[カード・木・停止段階の説明図](visual-explanation-08.md)に、全回の検証範囲は[検証記録](visual-explanation-v2-verification.json)にあります。以下の節にあるページ番号、「置き換え」、「3画像」「4画像」という記述は、初回に挿入したときの履歴で、現在の表示位置ではありません。現在、第03回の5つの学習行為の図は34ページ中のp31に、第14回のエラー後も続くREPLの図はp35に表示しています。

旧画像の `parser-term.png`（第08回「途中2」）と `closure-environments.png`（第10回の状態3・4）は、原稿の `v-if="false"` の中に非表示の参照として残しています。これらのページの表示には、native図のFigure08とFigure10を使っています。そのうえで、第08回では新しいカードと木の図、第10回ではクロージャの参照の図をあわせて使っています。旧4画像はどれも変更していません。新しい26画像は、それぞれのパスとSHA-256を公開検査に登録しました。公開検査は計30画像について、パスとSHAの両方を照合します。登録にない画像や、同じパスで内容が変わった画像は検査で失敗します。

第08・10・14回に、処理の途中状態を追うための図を追加しました。元の例、数値、コード、表、Mermaidの定義は原稿に保持しています。図を表示するページでは、対応する説明図を画像へ置き換えています。

| 図 | 使用ページ | 確かめる関係 |
| --- | --- | --- |
| [termの途中状態](../lectures/assets/illustrations/parser-term.png) | 第08回20ページ | `3`、`*`、`4`を読む順序、入力位置、返る部分AST |
| [クロージャの環境](../lectures/assets/illustrations/closure-environments.png) | 第10回19〜20ページ | 定義時の環境E5の保持と、呼び出し時の環境E3からの名前探索 |
| [エラー後も続くREPL](../lectures/assets/illustrations/repl-error-continuation.png) | 第14回30ページ | 同じ環境の`x = 5`を保ち、ゼロ除算の後の入力を処理する順序 |

画像は本人の許可を受けたCodex組み込み画像生成で作成し、元のコード・説明と照合して修正しました。返却結果に正確なモデルIDは含まれなかったため、特定の画像モデルで生成したとは記載しません。意味の確認には正式な`claude-opus-5-5`と独立レビューを用いています。

第10回では、同じ画像から生成時と呼び出し時の該当部分をそれぞれ表示します。全体像は上の画像リンクから確認できます。画像内の文章だけに説明を任せず、元の例と本文も原稿に残しています。

公開検査は、承認済みの3画像についてパスとSHA-256の両方を照合します。画像を差し替えるときは、コードとの対応と表示を再確認し、検査の値も更新してください。未知の画像や、同じパスで内容が変わった画像は検査に失敗します。

| ファイル | SHA-256 |
| --- | --- |
| `parser-term.png` | `7b33e8a98684d589c3f2d37ff640e08071742a5c5707162e6c03f72da790382a` |
| `closure-environments.png` | `d365da6df1b33eafa8f93f1d985d25755658c672b69e770cd695146170fd4559` |
| `repl-error-continuation.png` | `302fe417aa0b4405a1c7d0767d6b928fe5cc28348da8c76493ddfa01cb584f1d` |


## 第03回の学習行為

第03回p29へ[5つの学習行為](../lectures/assets/illustrations/learning-five-actions.png)を1枚追加しました。実Opus 5.5の既存設計とCodex向け指示を使い、Codexの組み込み画像生成で生成・編集し、原寸画像と完成PDFの独立レビューに合格しています。本文・数値・コードを画像だけに移していません。[工程と挿入条件](lesson03-image-brief.md)を参照してください。

新しい画像のSHA-256は `b50416152a50471accb16eca2d0472eacd5fd103648ee45623c53d5e5abe9683` です。前節の3画像も無変更で保持し、公開検査は4画像のパスとSHAを個別に照合します。

## 第11〜15回（方針転換後）の解説図

第11〜15回の解説図10枚は、`scripts/figures_pivot.py` が SVG（`lectures/assets/figures-src/`）を書き、`node scripts/render-figures.mjs` がスライドと同じフォント（Noto Sans JP / JetBrains Mono）で PNG にします。図中の木・式・数値は各回のスライドと例に合わせて手で決めているため、例を変えたら生成スクリプトも直し、再生成して表示を確認してから、下の SHA-256 と公開検査の値を更新してください。

| ファイル | SHA-256 |
| --- | --- |
| `11-flow-map.png` | `93afdbb65fac4c6e67f2464c35f62ecdb3d3580565eaa02162690a08ec86bb0f` |
| `11-tree-terms.png` | `7dafedc7c5962ce79be80e404e1210a439c5b609aff2f82957d56aaef42da3e2` |
| `11-dfs-vs-bfs.png` | `8b75c51b9245ac908aae4c3dbbf1a300f38ce3b8c9353640cbb0f402799a5c29` |
| `12-stack-vs-queue.png` | `df1fb43f0bf2070efbd8da6db3a371b0d1c15ef7d45564079fa931dff3b29693` |
| `12-recursion-count.png` | `fbd95001ff1b0acc06ec10fd932ae7e13dd22323d94f3cf2f6a5f6e75ab4c8b9` |
| `13-parse-stack.png` | `817f7f1297874c0c1bc905c86b2f2aa88f8c2b0d1efb219886b04ab1576d8628` |
| `13-eval-postorder.png` | `0d0d0e12478719cc7aa57e0a296575561fef021dc75716aa1293c260ba3dbe81` |
| `14-env-chain.png` | `b8b274cf7a4aeece6bf5eabd7a7c0cd5f7a8cd580020e298d080c96370439125` |
| `14-if-one-branch.png` | `1c0a144a7fc71c0309291f7ba600b66c9792b192b7ac8c1c4a97b2c246e714f7` |
| `15-interpreter-map.png` | `cd2a86d2c5ab822c3123cafc6674ce1734112123752c02b7725534f32950a6ec` |
