"""Explicit easy/medium/error CLI checks for each professor-facing compiler phase.

These additional tests were prepared with AI assistance during final review.
"""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def invoke(phase: str, filename: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / "main.py"), "--phase", phase,
         str(ROOT / "examples" / filename)],
        cwd=ROOT, capture_output=True, text=True,
    )


class PhaseMatrixTests(unittest.TestCase):
    def test_lex_easy(self):
        r = invoke("lex", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("PATCH", r.stdout)
        self.assertIn("line=1 col=1", r.stdout)

    def test_lex_medium(self):
        r = invoke("lex", "medium.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("1250ms", r.stdout)
        self.assertIn("220Hz", r.stdout)

    def test_lex_error(self):
        r = invoke("lex", "bad_lex.src")
        self.assertEqual(r.returncode, 2)
        self.assertIn("error[LEX001]", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_parse_easy(self):
        r = invoke("parse", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Patch('Demo')", r.stdout)
        self.assertIn("oscillator A", r.stdout)

    def test_parse_medium(self):
        r = invoke("parse", "medium.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Patch('Bright')", r.stdout)
        self.assertIn("attack = 100ms", r.stdout)

    def test_parse_error(self):
        r = invoke("parse", "bad_parse.src")
        self.assertEqual(r.returncode, 2)
        self.assertIn("error[SYN001]", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_sema_easy(self):
        r = invoke("sema", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Semantic analysis passed", r.stdout)

    def test_sema_medium(self):
        r = invoke("sema", "medium.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Patch: Bright", r.stdout)

    def test_sema_error(self):
        r = invoke("sema", "bad_level.src")
        self.assertEqual(r.returncode, 2)
        self.assertIn("error[SEM007]", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_ir_easy(self):
        r = invoke("ir", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["frequency_hz"], 220.0)
        self.assertEqual(data["ir_version"], 1)

    def test_ir_medium(self):
        r = invoke("ir", "medium.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["start_sec"], 0.25)
        self.assertEqual(data["attack_sec"], 0.1)
        self.assertEqual(data["preview_duration_sec"], 1.25)

    def test_ir_error(self):
        r = invoke("ir", "bad_source.src")
        self.assertEqual(r.returncode, 2)
        self.assertIn("error[SEM009]", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
