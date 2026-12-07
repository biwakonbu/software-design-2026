; 01 変数と print (TODO 14-1, 14-2, 14-3 と print)
; 実行: python3 mylisp.py programs/01-variables-print.lisp   (自分の mylisp フォルダで)
;
; 期待される出力:
; 120
; 3
; 360
; 合計は
; 360
; 400

(setq price 120)          ; 変数表に price → 120 を入れる
(setq count 3)
(print price)
(print count)
(setq total (* price count))
(print total)
(print "合計は")
(print total)
(setq total (+ total 40)) ; 同じ名前に入れ直すと、表の値が書き換わる
(print total)
