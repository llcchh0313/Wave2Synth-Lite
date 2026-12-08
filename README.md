# Wave2Synth Lite — SynthIR Compiler and Wavetable Audio Renderer

**EC3204 · Compiler Project (Fall 2026)**

Wave2Synth Lite is a small domain-specific language (DSL) compiler for controlling an audio-based wavetable synthesizer. A user describes a patch in **SynthIR**; the compiler converts it into a validated, normalized **JSON intermediate representation (IR)**. The audio backend uses that IR and the referenced source WAV to extract one cycle, build a wavetable, and render a playable preview. You can run both stages with a single `main.py` command or inspect compiler phases separately.

```text
SynthIR (.src)
  └── lexer → parser / AST → semantic checks → JSON IR
                                                │
                                                ▼
source WAV ──────────────────────────→ audio backend
                                        ├── output/<patch>_wavetable.wav
                                        └── output/<patch>_preview.wav
```

## Requirements

- **Python 3.10 or newer**; no third-party packages (standard library only).
- Windows PowerShell, Git Bash, or Linux/macOS terminal.
- Run commands from the project root (`Wave2Synth-Lite/`).
- `assets/A3_sine.wav` is included as a demonstration input.

A virtual environment is **optional**. On Windows, use `py` instead of `python` if that is your working Python launcher.

## Quick start: compile and render with one command

Run these commands at the project root. `main.py` first validates and compiles the `.src` source, saves the JSON IR, and then invokes the existing audio backend to render WAV files.

**Windows PowerShell:**

```powershell
py main.py examples/demo.src
Invoke-Item .\output\Demo_preview.wav
```

**Git Bash / Linux / macOS:**

```bash
python main.py examples/demo.src
```

The first command produces:

```text
output/
  demo.ir.json
  Demo_wavetable.wav
  Demo_preview.wav
```

You can select a different generated-output folder with `--output-dir DIR`. A valid source WAV must already exist at the path specified by `source` in the `.src` file. **Audio-to-SynthIR (`WAV -> .src`) automatic analysis is not implemented.**

## 1. Compile SynthIR (phase-by-phase demo)

The professor-facing interface is `./run.sh --phase lex|parse|sema|ir SOURCE_FILE`.

**Git Bash / Linux:**

```bash
./run.sh --phase lex examples/demo.src
./run.sh --phase parse examples/demo.src
./run.sh --phase sema examples/demo.src
./run.sh --phase ir examples/demo.src
```

**Windows PowerShell:**

```powershell
py main.py --phase lex examples/demo.src
py main.py --phase parse examples/demo.src
py main.py --phase sema examples/demo.src
py main.py --phase ir examples/demo.src
```

Each phase runs all prerequisites: `parse` runs the lexer first; `sema` also parses and validates the WAV reference; `ir` produces **JSON only on stdout**. Diagnostic messages go to stderr. Compiler exit codes are `0` (success), `2` (invalid input), and `1` (unexpected internal error). Error format: `FILE:LINE:COLUMN: error[CODE]: MESSAGE`.

## 2. Alternative: compile and render in separate commands

The separate commands below are still supported. They are useful when you want to inspect or reuse the JSON IR or demonstrate the boundary between the compiler and audio backend.

**Windows PowerShell** — compile the demo and render it using the audio CLI (`audio/__main__.py`):

```powershell
New-Item -ItemType Directory -Force output | Out-Null
py main.py --phase ir examples/demo.src | Set-Content -Encoding utf8 output/demo.ir.json
if ($LASTEXITCODE -ne 0) { throw "SynthIR compilation failed" }
py -m audio output/demo.ir.json
Invoke-Item output/Demo_preview.wav
```

`Set-Content -Encoding utf8` produces an encoding supported by the audio CLI, including in Windows PowerShell 5.1. If the compiler fails, do not render its output.

**Git Bash / Linux:**

```bash
mkdir -p output
./run.sh --phase ir examples/demo.src > output/demo.ir.json && python -m audio output/demo.ir.json
```

**Generated files (ignored by Git):**

- `output/Demo_wavetable.wav`: 2,048 samples, one normalized waveform cycle.
- `output/Demo_preview.wav`: 44.1 kHz, mono, 16-bit PCM, 1.4 seconds in this demo (1.0 s before note-off plus 0.4 s release).

The audio API is `from audio import generate_audio, AudioGenerationError`; call `generate_audio(ir, project_root, output_dir)`. See [`docs/AUDIO.md`](docs/AUDIO.md) and [`docs/IR_CONTRACT.md`](docs/IR_CONTRACT.md).

## 3. Example SynthIR syntax

```text
patch "Demo" {
    oscillator A {
        source = "assets/A3_sine.wav";
        pitch = A3;
        start = 0.50s;
        level = 0.80;
    }
    envelope AMP {
        attack = 0.10s;
        release = 0.40s;
    }
    preview_duration = 1.00s;
}
```

The compiler normalizes `A3` to `220.0` Hz and `100ms` to `0.1` seconds. It accepts natural-note names such as `A3` and numeric pitches such as `220Hz`.

**Lite scope:** one oscillator, optional attack/release envelope, valid relative mono PCM WAV source. This is **not** an automatic audio-to-Serum converter: it does not implement automatic pitch detection, full ADSR/filter routing, complete audio transcription, or Serum preset export.

## 4. Errors and tests

**PowerShell:**

```powershell
py -m unittest discover -s tests -v
py main.py --phase sema examples/bad_level.src
$LASTEXITCODE
```

**Git Bash / Linux:**

```bash
python -m unittest discover -s tests -v
./run.sh --phase sema examples/bad_level.src; echo $?
```

The invalid `level` example must report `error[SEM007]` and return exit code `2`. Other examples include `bad_lex.src`, `bad_parse.src`, `bad_unit.src`, `bad_source.src`, `empty.src`, and `garbage.src`. The test suite exercises the frontend, IR format, audio rendering and input errors. For an explicit easy/medium/error case in **each** compiler phase, run `tests/test_phase_matrix.py` as part of test discovery.

See [`docs/errors.md`](docs/errors.md) for the implemented error codes and sample commands.

## 5. Project layout

```text
assets/           Tracked WAV demo input
compiler/         Lexer, recursive-descent parser, AST, semantic checks, IR
audio/            WAV reader, cycle resampler, synthesizer and audio CLI
docs/             Error codes, audio API, IR contract, AI use disclosure
examples/         Valid and invalid SynthIR samples
tests/            Frontend, audio, and phase-matrix tests
main.py           Compiler phase CLI and one-command audio rendering entry point
run.sh            Professor-facing shell entry point
requirements.txt  Standard-library-only environment note
.gitignore        Excludes bytecode, local environments and generated output
```

## 6. Team contributions and reproducibility

The compiler teammate worked on `compiler/`, `main.py`, `run.sh`, and compiler-facing tests; the audio teammate worked on `audio/` and audio-facing tests. The stable hand-off is the JSON IR described in `docs/IR_CONTRACT.md`.

Development history and contributions can be inspected in GitHub commits and pull requests. The team documents AI assistance and test provenance in [`docs/AI_USAGE.md`](docs/AI_USAGE.md). Both contributors should be ready to explain the code they present, including error handling and the AST-to-IR distinction.

Do not commit `output/`, `demo_ir.json`, `.venv/`, `__pycache__/`, or other locally generated files.
