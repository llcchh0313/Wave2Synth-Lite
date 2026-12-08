# SynthIR → Audio Backend: IR v1 Contract

The compiler CLI (`main.py --phase ir`) emits one **JSON object** on stdout. The audio backend (`python -m audio INPUT_IR.json` or `audio.generate_audio(ir, project_root, output_dir)`) consumes the same object. This interface was agreed between the compiler and audio modules; change field names or units only after updating both modules and tests.

## Example

```json
{
  "ir_version": 1,
  "patch": "Demo",
  "source": "assets/A3_sine.wav",
  "frequency_hz": 220.0,
  "start_sec": 0.5,
  "level": 0.8,
  "attack_sec": 0.1,
  "release_sec": 0.4,
  "preview_duration_sec": 1.0,
  "wavetable_size": 2048,
  "output_sample_rate_hz": 44100
}
```

## Field meanings

| Field | Meaning |
|---|---|
| `ir_version` | Must be integer `1` |
| `patch` | Name used for output filenames; must be a safe filename component |
| `source` | Source WAV path **relative to the project root**, not to `examples/` |
| `frequency_hz` | Target preview frequency and duration of the waveform cycle extracted from the source |
| `start_sec` | Starting position **within the source WAV** for cycle extraction |
| `level` | Preview peak amplitude multiplier, from `0` to `1` |
| `attack_sec` | Linear attack time, in seconds |
| `release_sec` | Linear release time, in seconds |
| `preview_duration_sec` | Note-off time in seconds; **release begins** at this time |
| `wavetable_size` | Exactly `2048` normalized cycle samples |
| `output_sample_rate_hz` | Exactly `44100` Hz |

The total preview WAV length is `preview_duration_sec + release_sec`. IR v1 describes a **single oscillator** and an optional envelope. The compiler supports natural notes (`A3`, `C4`, etc.) and numeric note frequencies (`220Hz`). For example, `A3` is lowered to `220.0` Hz, and `100ms` is lowered to `0.1` seconds. These conversions distinguish normalized IR from the original AST.

## Interface and failures

- Success from compiler: stdout is valid JSON; error diagnostics use stderr.
- Compiler invalid input: exit code `2`; internal compiler error: `1`.
- Audio API: `generate_audio(ir: dict, project_root: str, output_dir: str) -> dict` returns `wavetable_path` and `preview_path` (absolute paths) or raises `AudioGenerationError`.
- Audio CLI: `python -m audio output/demo.ir.json`, with optional `--project-root` and `--output-dir`; invalid audio input exits with code `1`.
- Output: `output/<patch>_wavetable.wav` and `output/<patch>_preview.wav`, mono 16-bit PCM at 44.1 kHz.

A full demo is documented in [`AUDIO.md`](AUDIO.md).
