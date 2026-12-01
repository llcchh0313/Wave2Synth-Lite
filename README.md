# Wave2Synth Lite — SynthIR compiler starter

EC3204 frontend demo-ready foundation. This version implements `lex`, `parse`, `sema`, and `ir` and **does not yet generate WAV audio**. The audio teammate implements the backend separately.

## Run

Python 3.10+ required. In VS Code PowerShell:

```powershell
python main.py --phase lex examples/demo.src
python main.py --phase parse examples/demo.src
python main.py --phase sema examples/demo.src
python main.py --phase ir examples/demo.src
python -m unittest discover -s tests -v
```

In Git Bash or Linux (same commands required by the professor):

```bash
./run.sh --phase lex examples/demo.src
./run.sh --phase parse examples/demo.src
./run.sh --phase sema examples/demo.src
./run.sh --phase ir examples/demo.src
./run.sh --phase ir examples/bad_level.src; echo $?
```

On success the exit code is 0; bad input returns 2; an internal bug returns 1.
Errors have the form `file:line:column: error[SEM007]: ...`.

## Syntax (Lite)

```text
patch "Demo" {
  oscillator A {
    source = "assets/A3_sine.wav";
    pitch = A3;
    start = 0.50s;
    level = 0.80;
  }
  envelope AMP {
    attack = 100ms;
    release = 0.40s;
  }
  preview_duration = 1.0s;
}
```

No filter, route, ADSR sustain, automatic audio analysis, or SerumPreset output in this Lite grammar. This is intentionally small to protect the compiler marks.

## Team split

- Compiler teammate: `compiler/`, `main.py`, `run.sh`, language/semantic tests.
- Audio teammate: `audio/` (kept in their separate branch), WAV extraction/resampling/preview synthesis.
- Agreed data exchange: `docs/IR_CONTRACT.md`.
- Both: demo tests, error documentation and honest `docs/AI_USAGE.md`.

Do not commit Python cache, virtual environments, or generated audio.
