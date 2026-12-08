"""Tests for one-command compile-and-render mode."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]


class OneCommandTests(unittest.TestCase):
    def test_render_demo_creates_ir_and_wavs(self):
        with tempfile.TemporaryDirectory() as directory:
            process = subprocess.run(
                [sys.executable, str(ROOT / "main.py"),
                 str(ROOT / "examples" / "demo.src"),
                 "--output-dir", directory],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(process.returncode, 0, process.stderr)
            output = Path(directory)
            ir = json.loads((output / "demo.ir.json").read_text(encoding="utf-8"))
            self.assertEqual(ir["frequency_hz"], 220.0)
            self.assertTrue((output / "Demo_wavetable.wav").is_file())
            preview = output / "Demo_preview.wav"
            self.assertTrue(preview.is_file())
            with wave.open(str(preview), "rb") as audio:
                self.assertEqual(audio.getframerate(), 44100)
                self.assertEqual(audio.getnframes(), 61740)

    def test_invalid_source_does_not_render(self):
        with tempfile.TemporaryDirectory() as directory:
            process = subprocess.run(
                [sys.executable, str(ROOT / "main.py"),
                 str(ROOT / "examples" / "bad_level.src"),
                 "--output-dir", directory],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(process.returncode, 2)
            self.assertIn("error[SEM007]", process.stderr)
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
