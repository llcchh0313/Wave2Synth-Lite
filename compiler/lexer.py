"""Hand-written SynthIR lexer with source locations for demo output."""
from dataclasses import dataclass
import re
from .errors import CompileError

KEYWORDS = {"patch": "PATCH", "oscillator": "OSCILLATOR", "envelope": "ENVELOPE"}
SYMBOLS = {"{": "LBRACE", "}": "RBRACE", "=": "ASSIGN", ";": "SEMICOLON"}
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?(?:Hz|ms|s)?\Z")

@dataclass(frozen=True)
class Token:
    kind: str
    text: str
    line: int
    column: int
    value: str | None = None


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    pos, line, col = 0, 1, 1
    n = len(source)

    def advance(text: str) -> None:
        nonlocal pos, line, col
        for c in text:
            if c == "\n":
                line += 1
                col = 1
            else:
                col += 1
        pos += len(text)

    while pos < n:
        c = source[pos]
        if c.isspace():
            advance(c)
            continue
        if source.startswith("//", pos):
            stop = source.find("\n", pos)
            if stop < 0:
                stop = n
            advance(source[pos:stop])
            continue

        here_line, here_col = line, col
        if c in SYMBOLS:
            tokens.append(Token(SYMBOLS[c], c, here_line, here_col))
            advance(c)
            continue
        if c == '"':
            i = pos + 1
            chars: list[str] = []
            while i < n and source[i] != '"':
                ch = source[i]
                if ch == "\n":
                    raise CompileError("LEX002", "unterminated string literal", here_line, here_col)
                if ch == "\\":
                    if i + 1 >= n or source[i + 1] not in ('"', "\\"):
                        raise CompileError("LEX002", "invalid string escape", here_line, here_col)
                    chars.append(source[i + 1]); i += 2
                else:
                    chars.append(ch); i += 1
            if i == n:
                raise CompileError("LEX002", "unterminated string literal", here_line, here_col)
            raw = source[pos:i + 1]
            tokens.append(Token("STRING", raw, here_line, here_col, "".join(chars)))
            advance(raw)
            continue
        if c.isdigit():
            i = pos
            while i < n and (source[i].isalnum() or source[i] in "._"):
                i += 1
            raw = source[pos:i]
            if not NUMBER_RE.fullmatch(raw):
                raise CompileError("LEX003", f"invalid number '{raw}'", here_line, here_col)
            kind = "NUMBER_UNIT" if raw.endswith(("Hz", "ms", "s")) else "NUMBER"
            tokens.append(Token(kind, raw, here_line, here_col, raw))
            advance(raw)
            continue
        if c.isalpha() or c == "_":
            i = pos + 1
            while i < n and (source[i].isalnum() or source[i] == "_"):
                i += 1
            raw = source[pos:i]
            tokens.append(Token(KEYWORDS.get(raw, "IDENT"), raw, here_line, here_col, raw))
            advance(raw)
            continue
        raise CompileError("LEX001", f"unexpected character {c!r}", here_line, here_col)
    tokens.append(Token("EOF", "", line, col))
    return tokens
