"""calc11.py の動作確認。このフォルダで `python3 -m unittest test_calc11` と実行する。"""
import io
import contextlib
import unittest

import calc11
from calc11 import CalcError, Node, evaluate, parse, tokenize


def calc(text, env=None):
    return evaluate(parse(tokenize(text)), {} if env is None else env)


def run_cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = calc11.main(list(args))
    return code, out.getvalue(), err.getvalue()


class TokenizeTests(unittest.TestCase):
    def test_tokens_are_a_list_in_reading_order(self):
        self.assertEqual(tokenize("12 + 3.5*値段"), ["12", "+", "3.5", "*", "値段"])

    def test_full_width_input_is_normalized(self):
        self.assertEqual(tokenize("１＋２＊（３）"), ["1", "+", "2", "*", "(", "3", ")"])

    def test_unknown_character(self):
        with self.assertRaisesRegex(CalcError, "3 文字目"):
            tokenize("1 ? 2")


class ParseTests(unittest.TestCase):
    def test_multiplication_goes_deeper(self):
        self.assertEqual(parse(tokenize("1 + 2 * 3")), Node("+", 1, Node("*", 2, 3)))

    def test_weaker_operator_becomes_root(self):
        self.assertEqual(parse(tokenize("1 * 2 + 3")), Node("+", Node("*", 1, 2), 3))

    def test_left_associative(self):
        self.assertEqual(parse(tokenize("10 - 3 - 2")), Node("-", Node("-", 10, 3), 2))

    def test_parentheses_are_not_rotated(self):
        self.assertEqual(parse(tokenize("(1 + 2) * 3")), Node("*", Node("+", 1, 2), 3))

    def test_chain_of_strong_operators(self):
        self.assertEqual(parse(tokenize("1 + 2 * 3 * 4")),
                         Node("+", 1, Node("*", Node("*", 2, 3), 4)))

    def test_syntax_errors(self):
        for text in ["", "1 +", "(1 + 2", "1 2", "-5", "1.2.3", "* 3"]:
            with self.subTest(text=text), self.assertRaises(CalcError):
                parse(tokenize(text))


class EvaluateTests(unittest.TestCase):
    def test_values(self):
        cases = {"1 + 2 * 3": 7, "1 * 2 + 3": 5, "(1 + 2) * 3": 9, "10 - 3 - 2": 5,
                 "20 / 2 / 5": 2, "7 / 2": 3.5, "1.5 + 1.5": 3, "1 + 2 * 3 - 4": 3, "2 * (10 - 4) / 3": 4}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(calc(text), expected)

    def test_postorder_steps(self):
        steps = []
        evaluate(parse(tokenize("1 + 2 * 3")), {}, steps)
        self.assertEqual([value for _, _, value in steps], [1, 2, 3, 6, 7])
        self.assertEqual([depth for depth, _, _ in steps], [1, 2, 2, 1, 0])

    def test_divide_by_zero(self):
        with self.assertRaisesRegex(CalcError, "0 で割る"):
            calc("1 / (2 - 2)")

    def test_variable_lookup(self):
        self.assertEqual(calc("値段 * 3", {"値段": 120}), 360)

    def test_unknown_name_message(self):
        with self.assertRaisesRegex(CalcError, "「税込」は変数表にありません"):
            calc("税込 + 1", {"値段": 120})


class ProgramTests(unittest.TestCase):
    def test_variable_table_is_a_dict(self):
        env = {}
        self.assertEqual(calc11.run_line("値段 = 120", env), ("値段", 120))
        self.assertEqual(calc11.run_line("合計 = 値段 * 3", env), ("合計", 360))
        self.assertEqual(calc11.run_line("合計 + 10", env), (None, 370))
        self.assertEqual(env, {"値段": 120, "合計": 360})

    def test_variable_keeps_value_not_tree(self):
        env = {}
        for line in ["値段 = 120", "合計 = 値段 * 3", "値段 = 200"]:
            calc11.run_line(line, env)
        self.assertEqual(env["合計"], 360)

    def test_tree_kept_in_a_dict_is_computed_later(self):
        functions = {"計算": parse(tokenize("値段 * 3"))}
        self.assertEqual(evaluate(functions["計算"], {"値段": 120}), 360)
        self.assertEqual(evaluate(functions["計算"], {"値段": 200}), 600)

    def test_explicit_stack_matches_recursion(self):
        for text in ["1 + 2 * 3", "(1 + 2) * 3", "10 - 3 - 2", "8 / (3 - 1) + 4 * 2"]:
            with self.subTest(text=text):
                last = calc11.stack_rows(parse(tokenize(text)), {})[-1]
                self.assertIn(f"[{calc(text)}]", last)


class CliTests(unittest.TestCase):
    def test_trace_output(self):
        code, out, _ = run_cli("--tree", "--trace", "--stack", "1 + 2 * 3")
        self.assertEqual(code, 0)
        self.assertIn("└── *", out)
        self.assertIn("2 と 3 を取り出し、6 を積む", out)
        self.assertIn("1 + (2 * 3)", out)
        self.assertTrue(out.endswith("7\n"))

    def test_program_and_error(self):
        code, out, err = run_cli("値段 = 120", "税込 * 2")
        self.assertEqual(code, 1)
        self.assertIn("変数表: {'値段': 120}", out)
        self.assertIn("エラー: 「税込」は変数表にありません", err)


if __name__ == "__main__":
    unittest.main()
