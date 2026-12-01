import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import wave

from audio import AudioGenerationError, generate_audio

ROOT = Path(__file__).resolve().parents[1]


def setUpModule():
    global DEMO
    compiled = subprocess.run(
        [sys.executable, "main.py", "--phase", "ir", "examples/demo.src"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    DEMO = json.loads(compiled.stdout)


def read_wav(path):
    with wave.open(str(path), "rb") as wav:
        format_fields = (wav.getframerate(), wav.getnchannels(), wav.getsampwidth())
        return format_fields, struct.unpack(f"<{wav.getnframes()}h", wav.readframes(wav.getnframes()))


class AudioTests(unittest.TestCase):
    def test_demo_outputs(self):
        with TemporaryDirectory() as output:
            paths = generate_audio(DEMO, str(ROOT), output)
            table_fmt, table = read_wav(paths["wavetable_path"])
            preview_fmt, preview = read_wav(paths["preview_path"])
        self.assertEqual(table_fmt, (44100, 1, 2))
        self.assertEqual(preview_fmt, table_fmt)
        self.assertEqual(len(table), 2048)
        self.assertEqual(max(map(abs, table)), 32767)
        self.assertEqual(len(preview), 61740)
        # Count upward zero crossings during half a second at full amplitude.
        steady = preview[8820:30870]
        crossings = sum(a <= 0 < b for a, b in zip(steady, steady[1:]))
        self.assertEqual(crossings, 110)
        for start, end, expected in (
            (0.045, 0.055, 0.4), (0.25, 0.26, 0.8),
            (1.19, 1.21, 0.4), (1.39, 1.4, 0.015),
        ):
            peak = max(map(abs, preview[round(start * 44100):round(end * 44100)]))
            self.assertAlmostEqual(peak / 32767, expected, delta=0.045)

    def test_release_during_attack(self):
        with TemporaryDirectory() as output:
            ir = dict(DEMO, attack_sec=2.0, preview_duration_sec=0.5)
            paths = generate_audio(ir, str(ROOT), output)
            _, preview = read_wav(paths["preview_path"])
        peak = max(map(abs, preview[22050:22491]))
        self.assertAlmostEqual(peak / 32767, 0.2, delta=0.006)

    def test_input_errors(self):
        with TemporaryDirectory() as output:
            for override, error in (
                ({"source": "assets/missing.wav"}, "missing"),
                ({"start_sec": 1.999}, "does not fit"),
                ({"ir_version": 2}, "ir_version"),
            ):
                with self.subTest(override=override), self.assertRaisesRegex(AudioGenerationError, error):
                    generate_audio(dict(DEMO, **override), str(ROOT), output)

    def test_rejects_stereo_and_silence(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.wav"
            for channels, error in ((2, "mono"), (1, "silent")):
                with wave.open(str(path), "wb") as wav:
                    wav.setparams((channels, 2, 44100, 0, "NONE", "not compressed"))
                    wav.writeframes(bytes(44100 * channels * 2))
                with self.subTest(channels=channels), self.assertRaisesRegex(AudioGenerationError, error):
                    generate_audio(dict(DEMO, source=path.name), directory, directory)


if __name__ == "__main__":
    unittest.main()
