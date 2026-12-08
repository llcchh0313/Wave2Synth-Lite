# AI Usage Disclosure — Wave2Synth Lite (EC3204)

This document separates **observed facts** from attribution that cannot be verified from the shared project materials. Do not claim that any test or code was written entirely by hand unless its author can confirm it. Git commits establish changes submitted through an account, not whether AI helped write those changes.

## 1. Tools used and development phases

**OpenAI ChatGPT** was used as a coding and explanation assistant during the project. Documented assistance included:

- Planning a feasible Lite-scope DSL and a two-person split between compiler frontend and audio rendering.
- Providing an initial compiler starter and explaining Lexer, recursive-descent Parser, AST, Semantic Analysis, and IR generation.
- Suggesting CLI test commands, interpreting Git/branch state, troubleshooting Python environments, and explaining how to connect the compiler IR to the audio renderer.
- Helping review source files and revise this project's documentation before submission.

The **compiler teammate** handled the `compiler/` frontend, `main.py`, and `run.sh` workflow; the **audio teammate** contributed the `audio/` backend through a separate Git branch. Whether the audio teammate used other AI tools, and precisely which code they wrote or adapted, must be confirmed by that teammate; this record does **not** claim otherwise.

## 2. A useful AI-assisted example

ChatGPT helped explain the split between a source-preserving AST and a normalized, backend-facing JSON IR. For example, the code accepts `pitch = A3` / `attack = 100ms`; semantic analysis converts them into typed numerical values, and the IR contains `frequency_hz: 220.0` / `attack_sec: 0.1`. The team verified the resulting JSON with the compiler CLI and automated tests. This distinction is important to the live compiler demonstration.

Relevant files: `compiler/semantic.py`, `compiler/ir.py`, `docs/IR_CONTRACT.md`, and `tests/test_cli.py`.

## 3. An incorrect AI suggestion and how it was corrected

An earlier AI instruction suggested launching a locally named demo helper with `py generate_demo.py`. When the compiler teammate tried that command on the notebook after cloning the GitHub repository, it failed with **`No such file or directory`**: the helper was not a tracked project file. The correction was to use the **existing, version-controlled audio entry point** (`audio/__main__.py`) and pass it the compiler's JSON IR:

```powershell
New-Item -ItemType Directory -Force output | Out-Null
py main.py --phase ir examples/demo.src | Set-Content -Encoding utf8 output/demo.ir.json
if ($LASTEXITCODE -ne 0) { throw "SynthIR compilation failed" }
py -m audio output/demo.ir.json
```

This also avoids depending on a helper that exists only on one team member's computer. The corrected procedure is documented in the README and `docs/AUDIO.md`.

## 4. Tests: AI-assisted versus manually performed

- **AI-assisted starter tests:** `tests/test_cli.py` and its basic phase, IR, and error-path assertions originated with the AI-assisted compiler starter workflow. These are not presented as wholly hand-written tests.
- **Audio-team contribution:** `tests/test_audio.py` came with the audio teammate's branch and verifies generated WAV properties, release behavior, and input errors. Its exact AI-versus-hand-written authorship has **not been established from the shared material**; the audio teammate should disclose that accurately rather than having it guessed here.
- **Additional AI-assisted tests:** `tests/test_phase_matrix.py` was added during final project review to exercise easy, medium, and error inputs separately for each of the four compiler phases.
- **Human-run validation:** The compiler teammate actually ran the four CLI phases on `examples/demo.src`, executed the automated suite, and checked audio generation from the combined code. The existing suite previously reported **11/11 passing**; rerun it after the final revisions to obtain the new total.

The difference matters: *manually executing a test* does not prove that its Python test code was written manually. All tests and source code should be understood and reproducible during the instructor's live evaluation.

## 5. Files to explain line by line

The following are the team's **review targets**, not an assertion that every line has already been memorized:

| Person/area | File | Main points to explain |
|---|---|---|
| Compiler teammate | `compiler/lexer.py` | Token categories, source locations, comments, malformed literals, error positions |
| Compiler teammate | `compiler/semantic.py` | Required properties, type/unit and range checks, pitch-to-Hz conversion, WAV checks |
| Audio teammate | `audio/wavetable.py` | One-cycle interpolation, 2,048-sample table, peak normalization and silence rejection |
| Audio teammate | `audio/synthesizer.py` | IR validation, phase interpolation, attack/release gain and 16-bit PCM output |

Each teammate should personally verify they can walk through **at least two files** they present, including a valid input, a failing input, and the relevant tests.
