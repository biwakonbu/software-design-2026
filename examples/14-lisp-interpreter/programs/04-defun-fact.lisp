; 04 発展: defun と再帰 (TODO 14-7, 14-8)
; 実行: python3 mylisp.py programs/04-defun-fact.lisp   (自分の mylisp フォルダで)
;
; 期待される出力:
; 6
; 6
; 120
; 100

(defun sum (a b c) (+ a b c))
(print (sum 1 2 3))

; 再帰: fact が自分自身を呼ぶ。呼ぶたびに新しい変数表 (Env) ができる
(defun fact (n)
  (if (= n 0)
      1
      (* n (fact (- n 1)))))
(print (fact 3))
(print (fact 5))

; 関数の仮引数 a は、呼び出しごとの表に入る。外側の a は変わらない
(setq a 100)
(defun double (a) (* a 2))
(double 3)
(print a)
