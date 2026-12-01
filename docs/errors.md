# SynthIR error codes (Wave2Synth Lite)

Each error is printed as `FILE:LINE:COLUMN: error[CODE]: MESSAGE` and exits with code 2.

| Code | Meaning / trigger |
|---|---|
| LEX001 | Unexpected character (e.g. `@`) |
| LEX002 | Unterminated string or invalid string escape |
| LEX003 | Invalid numeric literal (e.g. `24OOHz`) |
| SYN001 | Invalid grammar or missing semicolon / brace |
| SEM001 | Missing oscillator block |
| SEM002 | More than one oscillator block (Lite supports one) |
| SEM003 | Required source or pitch property missing |
| SEM004 | Unknown property |
| SEM005 | Duplicate property in one scope |
| SEM006 | Incorrect value type or unit |
| SEM007 | Parameter outside allowed range or empty patch name |
| SEM008 | Unsupported pitch notation |
| SEM009 | WAV source missing or outside project root |
| SEM010 | One complete period cannot be extracted at requested start |
| SEM011 | More than one envelope block |
| SEM014 | Source is not an accepted mono PCM WAV |
| IO001 | Input source file cannot be read |

## Demonstration commands

`./run.sh --phase lex examples/bad_lex.src`

`./run.sh --phase parse examples/bad_parse.src`

`./run.sh --phase sema examples/bad_level.src`

`./run.sh --phase sema examples/bad_unit.src`

`./run.sh --phase sema examples/bad_source.src`

Be sure to test all the listed error paths before the final demo.
