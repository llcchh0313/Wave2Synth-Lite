# IR contract v1 (do not change without informing the audio teammate)

Input: JSON object produced by `./run.sh --phase ir examples/demo.src`.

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

The source WAV path is relative to the **project root**, not relative to `examples/`.
The phase `ir` outputs **only JSON to stdout**. Errors print to stderr.
The audio teammate implements `generate_audio(ir: dict, project_root: str, output_dir: str) -> dict`.
Target WAV assets: `output/<patch>_wavetable.wav` and `output/<patch>_preview.wav`.

This compiler currently supports one oscillator and an optional envelope. Only
natural notes (e.g. A3, C4) or numeric pitches (e.g. 220Hz) are allowed.
