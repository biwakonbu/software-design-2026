; 03 while (TODO 14-6)
; 実行: python3 mylisp.py programs/03-while-loop.lisp   (自分の mylisp フォルダで)
;
; 期待される出力:
; 3
; 2
; 1
; 発射!
; 15

; カウントダウン: 条件 (< 0 n) を毎回計算し直す
(setq n 3)
(while (< 0 n)
  (print n)
  (setq n (- n 1)))
(print "発射!")

; 1 から 5 までの合計
(setq i 1)
(setq sum 0)
(while (<= i 5)
  (setq sum (+ sum i))
  (setq i (+ i 1)))
(print sum)
