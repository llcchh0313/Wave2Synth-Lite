# Audio backend

From the project root in Git Bash or Linux:

```bash
mkdir -p output
bash run.sh --phase ir examples/demo.src > output/demo.ir.json &&
  python -m audio output/demo.ir.json
python -m unittest discover -s tests -v
```

In PowerShell, use the compiler success code to decide whether to render:

```powershell
New-Item -ItemType Directory -Force output | Out-Null
python main.py --phase ir examples/demo.src | Set-Content -Encoding utf8 output/demo.ir.json
if ($LASTEXITCODE -eq 0) { python -m audio output/demo.ir.json }
```

The demo uses the tracked 2-second 220 Hz `assets/A3_sine.wav`. Open
`output/Demo_preview.wav` in any WAV player to hear the attack and release.
It has 61,740 frames (1.4 seconds). `output/Demo_wavetable.wav` contains
2,048 frames for one cycle. Both files are mono 44,100 Hz 16-bit PCM.

For Python callers, `from audio import generate_audio, AudioGenerationError`.
Call `generate_audio(ir, project_root, output_dir)` with the validated IR v1
dictionary. The result contains absolute `wavetable_path` and `preview_path`.
Input failures raise `AudioGenerationError` and the CLI reports them on stderr
with exit code 1. The CLI paths and compiler use the current directory as the
project root by default.

Input supports mono 8-, 16-, 24-, and 32-bit integer PCM. Frequency must be
below half both sample rates. A silent cycle cannot be normalized. The release
starts at the envelope gain at note-off, including when note-off occurs
during the attack. On a source ending exactly at the cycle boundary, linear
interpolation holds the last available sample if its right neighbor is absent.
