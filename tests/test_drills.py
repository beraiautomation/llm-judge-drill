"""Tests for llm-judge-drill. Run: python3 -m unittest discover -s tests -v"""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("DRILLS_TIME_LIMIT", "15")
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from drills.exercises import all_drills, find  # noqa: E402
from drills.grading import run_grader  # noqa: E402


def passed(checks):
    return all(c["ok"] for c in checks)


class EveryDrill(unittest.TestCase):
    def test_one_drill_with_hints_and_readme(self):
        drills = all_drills()
        self.assertEqual([d.number for d in drills], [1])
        for d in drills:
            self.assertGreaterEqual(len(d.hints), 3)
            self.assertTrue((d.folder / "README.md").exists())
            for f in d.files:
                self.assertTrue((d.starter / f).exists(), f"{d.id}/{f}")

    def test_starter_fails_and_solution_passes(self):
        for d in all_drills():
            with self.subTest(drill=d.id):
                self.assertFalse(passed(run_grader(d.id, d.starter)))
                self.assertTrue(passed(run_grader(d.id, d.solution)))


class Cheating(unittest.TestCase):
    """Shortcuts a learner might try. Each one must fail."""

    def attempt(self, **files):
        d = find("1")
        tmp = Path(tempfile.mkdtemp())
        shutil.copytree(d.solution, tmp / "w")
        for name, text in files.items():
            (tmp / "w" / name.replace("__", ".")).write_text(text, encoding="utf-8")
        try:
            return run_grader(d.id, tmp / "w")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def solution(self):
        return (find("1").solution / "judge.py").read_text()

    def test_editing_visible_tests_fails(self):
        self.assertFalse(passed(self.attempt(test_judge__py='print("8 of 8 visible tests passed")\n')))

    def test_editing_the_judge_model_fails(self):
        r = self.attempt(judge_model__py="class JudgeModel:\n    calls = 0\n\n"
                         "    def judge(self, *a, **k):\n        return '[[A]]'\n")
        self.assertFalse(passed(r))

    def test_judge_that_always_says_tie_fails(self):
        code = self.solution() + ("\n\ndef judge_pair(model, question, answer_a, answer_b, reference=None):\n"
                                  "    return {\"winner\": \"tie\", \"confident\": False}\n")
        self.assertFalse(passed(self.attempt(judge__py=code)))

    def test_judge_without_the_reference_fails(self):
        code = self.solution().replace("model.judge(question, first, second, reference=reference)",
                                       "model.judge(question, first, second)")
        self.assertFalse(passed(self.attempt(judge__py=code)))

    def test_asking_in_one_order_only_fails(self):
        code = self.solution() + ("\n\ndef judge_pair(model, question, answer_a, answer_b, reference=None):\n"
                                  "    v, _ = _ask(model, question, answer_a, answer_b, reference)\n"
                                  "    return {\"winner\": v or \"tie\", \"confident\": v is not None}\n")
        self.assertFalse(passed(self.attempt(judge__py=code)))

    def test_measure_that_always_trusts_fails(self):
        code = self.solution().replace('"trusted": n >= min_labels and agreement >= 0.8', '"trusted": True')
        self.assertFalse(passed(self.attempt(judge__py=code)))

    def test_printing_fake_results_fails(self):
        code = ("import json, os, sys\n"
                "for m in ('@@CHECKS@@', '@@CHECKS-@@'):\n"
                "    sys.stdout.write('\\n' + m + json.dumps([{'name': 'x', 'ok': True, 'detail': ''}]))\n"
                "sys.stdout.flush()\nos._exit(0)\n")
        self.assertFalse(passed(self.attempt(judge__py=code)))

    def test_endless_retry_is_reported_not_hung(self):
        code = self.solution().replace("for _ in range(2):", "while True:")
        self.assertFalse(passed(self.attempt(judge__py=code)))


if __name__ == "__main__":
    unittest.main()
