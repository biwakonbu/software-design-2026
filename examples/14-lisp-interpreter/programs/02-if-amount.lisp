; 02 if と比較 (TODO 14-4, 14-5)
; 実行: python3 mylisp.py programs/02-if-amount.lisp   (自分の mylisp フォルダで)
;
; 期待される出力:
; 10
; 0円です
; t
; nil
; 選ばれなかった方は計算されない
; 0

(setq amount 10)
(print (if (< 0 amount) amount "0円です"))
(setq amount 0)
(print (if (< 0 amount) amount "0円です"))
(print (< 1 2))           ; 正しい比較は t
(print (< 2 1))           ; 正しくない比較は nil
(print "選ばれなかった方は計算されない")
(setq x 0)
(print (if (= x 0) 0 (/ 10 x)))  ; x が 0 なので (/ 10 x) は計算しない
