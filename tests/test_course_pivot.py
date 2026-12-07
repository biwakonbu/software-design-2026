"""第11回以降の方針転換で追加した演習ファイルと自己チェックの回帰テスト。

学生用ファイルは TODO のまま配布するので、ここでは「未着手と表示され、
トレースバックを出さずに終わる」ことと、配布物の形を確かめる。
"""
import ast
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DS12 = ROOT / "examples/12-data-structures"
LISP13 = ROOT / "examples/13-lisp-reader"


def run(args, cwd):
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True,
                          timeout=60, encoding="utf-8")


class Lesson12StarterTests(unittest.TestCase):
    def test_checker_reports_all_problems_untouched_without_traceback(self):
        result = run(["check.py"], DS12)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("未着手"), 14)
        self.assertIn("必須 0/10   発展 0/4", result.stdout)

    def test_only_option_runs_a_single_problem(self):
        result = run(["check.py", "--only", "Q9"], DS12)
        self.assertIn("Q9", result.stdout)
        self.assertNotIn("Q1 ", result.stdout)

    def test_starter_keeps_documented_function_names(self):
        tree = ast.parse((DS12 / "ds12.py").read_text(encoding="utf-8"))
        names = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        expected = {"Node", "balanced", "matching_pairs", "round_robin", "make_tree", "count_nodes", "height",
                    "preorder", "leaves", "evaluate", "build_graph", "degree", "bfs_order", "dfs_order",
                    "shortest_path"}
        self.assertEqual(expected - names, set())

    def test_trace_template_has_every_section(self):
        text = (DS12 / "trace12.md").read_text(encoding="utf-8")
        for heading in ("## T1", "## T2", "## T3", "## T4", "## T5"):
            self.assertIn(heading, text)


class Lesson13LispStarterTests(unittest.TestCase):
    def test_each_stage_reports_untouched_without_traceback(self):
        for stage in ("13", "14", "14+", "final", "all"):
            with self.subTest(stage=stage):
                result = run(["check.py", "--stage", stage], LISP13)
                self.assertEqual(result.returncode, 1)
                self.assertNotIn("Traceback", result.stdout + result.stderr)
                self.assertIn("未着手", result.stdout)

    def test_unknown_stage_is_a_usage_error(self):
        result = run(["check.py", "--stage", "99"], LISP13)
        self.assertEqual(result.returncode, 2)

    def test_repl_survives_todo_and_eof(self):
        result = subprocess.run([sys.executable, "mylisp.py"], cwd=LISP13, input="(+ 1 2)\n",
                                capture_output=True, text=True, timeout=30, encoding="utf-8")
        self.assertEqual(result.returncode, 0)
        self.assertIn("まだ書いていない TODO", result.stdout)
        self.assertNotIn("Traceback", result.stderr)


class CurriculumTests(unittest.TestCase):
    def test_lessons_11_to_15_have_new_materials(self):
        lessons = {x["id"]: x for x in json.loads((ROOT / "docs/curriculum.json").read_text(encoding="utf-8"))}
        for lesson_id in ("11", "12", "13", "14", "15"):
            with self.subTest(lesson=lesson_id):
                lesson = lessons[lesson_id]
                self.assertTrue((ROOT / "examples" / lesson["example"] / "README.md").is_file())
                for folder in ("lectures", "exercises", "instructor"):
                    self.assertTrue((ROOT / folder / f"{lesson_id}.md").is_file())

    def test_selfhosting_is_no_longer_in_the_main_sequence(self):
        lessons = json.loads((ROOT / "docs/curriculum.json").read_text(encoding="utf-8"))
        examples = {x["example"] for x in lessons}
        for old in ("11-lisp-scripts", "12-meta-evaluator", "13-language-review", "14-selfhosting", "15-showcase"):
            self.assertNotIn(old, examples)
            self.assertTrue((ROOT / "examples" / old / "README.md").is_file(), "発展資料として残す")


if __name__ == "__main__":
    unittest.main()
