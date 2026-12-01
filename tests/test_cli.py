import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(phase, file):
    return subprocess.run([sys.executable, str(ROOT / "main.py"), "--phase", phase,
                           str(ROOT / "examples" / file)], cwd=ROOT,
                          capture_output=True, text=True)


class CompilerCLITests(unittest.TestCase):
    def test_lex_easy(self):
        r = run("lex", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("line=", r.stdout)
        self.assertIn("col=", r.stdout)
        self.assertIn("PATCH", r.stdout)

    def test_parse_easy(self):
        r = run("parse", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Patch('Demo')", r.stdout)
        self.assertIn("oscillator A", r.stdout)
        self.assertIn("envelope AMP", r.stdout)

    def test_sema_easy(self):
        r = run("sema", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Semantic analysis passed", r.stdout)

    def test_ir_demo_matches_team_contract(self):
        r = run("ir", "demo.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["ir_version"], 1)
        self.assertEqual(d["frequency_hz"], 220)
        self.assertEqual(d["start_sec"], 0.5)
        self.assertEqual(d["wavetable_size"], 2048)
        self.assertEqual(d["output_sample_rate_hz"], 44100)
        self.assertEqual(len(d), 11)

    def test_medium_normalizes_units(self):
        r = run("ir", "medium.src")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["attack_sec"], 0.1)
        self.assertEqual(d["preview_duration_sec"], 1.25)
        self.assertEqual(d["start_sec"], 0.25)

    def test_error_paths(self):
        expected = {"bad_lex.src":"LEX001", "bad_parse.src":"SYN001",
                    "bad_level.src":"SEM007", "bad_unit.src":"SEM006",
                    "bad_source.src":"SEM009", "garbage.src":"LEX001",
                    "empty.src":"SYN001"}
        for file, code in expected.items():
            with self.subTest(file=file):
                r = run("ir", file)
                self.assertEqual(r.returncode, 2, (r.stdout, r.stderr))
                self.assertIn(f"error[{code}]", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_ir_stdout_stays_pure_json(self):
        r = run("ir", "demo.src")
        self.assertEqual(r.stderr, "")
        self.assertTrue(r.stdout.startswith("{"))


if __name__ == "__main__":
    unittest.main()
