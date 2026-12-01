"""Source-independent semantic checks, then WAV-asset validation."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
import wave
from .ast_nodes import Assignment, Block, Patch
from .lexer import Token
from .errors import CompileError

NUMBER = re.compile(r"(\d+(?:\.\d+)?)(Hz|ms|s)?\Z")
NOTE = re.compile(r"([A-G])([0-8])\Z")
NOTE_OFFSETS = {"C":0, "D":2, "E":4, "F":5, "G":7, "A":9, "B":11}

@dataclass(frozen=True)
class ValidatedPatch:
    patch: str
    source: str
    oscillator: str
    envelope: str | None
    pitch_expression: str
    frequency_hz: float
    start_sec: float
    level: float
    attack_sec: float
    release_sec: float
    preview_duration_sec: float


def bad(code: str, msg: str, token: Token) -> None:
    raise CompileError(code, msg, token.line, token.column)


def collect(assignments: list[Assignment], allowed: set[str]) -> dict[str, Assignment]:
    found = {}
    for a in assignments:
        if a.name.text not in allowed:
            bad("SEM004", f"unknown property '{a.name.text}'", a.name)
        if a.name.text in found:
            bad("SEM005", f"duplicate property '{a.name.text}'", a.name)
        found[a.name.text] = a
    return found


def required(props: dict[str, Assignment], key: str, at: Token) -> Assignment:
    if key not in props:
        bad("SEM003", f"missing required property '{key}'", at)
    return props[key]


def scalar(a: Assignment, unit: str | None, field: str) -> float:
    m = NUMBER.fullmatch(a.value.text)
    if m is None or (unit is None and m.group(2) is not None) or (unit is not None and m.group(2) not in ({"s", "ms"} if unit == "time" else {unit})):
        bad("SEM006", f"invalid type/unit for '{field}'", a.value)
    value = float(m.group(1))
    if unit == "time" and m.group(2) == "ms":
        value /= 1000
    return value


def in_range(a: Assignment, value: float, lo: float, hi: float, field: str) -> float:
    if not lo <= value <= hi or not math.isfinite(value):
        bad("SEM007", f"'{field}' must be between {lo} and {hi}", a.value)
    return value


def get_time(props: dict[str, Assignment], key: str, default: float, hi: float) -> float:
    if key not in props:
        return default
    a = props[key]
    return in_range(a, scalar(a, "time", key), 0, hi, key)


def pitch_to_hz(a: Assignment) -> float:
    if a.value.kind == "NUMBER_UNIT":
        value = scalar(a, "Hz", "pitch")
        return in_range(a, value, 20, 20000, "pitch")
    if a.value.kind == "IDENT":
        m = NOTE.fullmatch(a.value.text)
        if m:
            note, octave = m.groups()
            midi = 12 * (int(octave) + 1) + NOTE_OFFSETS[note]
            return round(440 * 2 ** ((midi - 69) / 12), 6)
    bad("SEM008", f"invalid pitch '{a.value.text}' (use A3 or 220Hz)", a.value)


def validate(patch: Patch, root: Path) -> ValidatedPatch:
    if not patch.name.value:
        bad("SEM007", "patch name must not be empty", patch.name)
    top = collect(patch.assignments, {"preview_duration"})
    osc_blocks = [b for b in patch.blocks if b.kind.kind == "OSCILLATOR"]
    env_blocks = [b for b in patch.blocks if b.kind.kind == "ENVELOPE"]
    if not osc_blocks:
        bad("SEM001", "patch requires an oscillator block", patch.name)
    if len(osc_blocks) > 1:
        bad("SEM002", "Lite version supports only one oscillator", osc_blocks[1].name)
    if len(env_blocks) > 1:
        bad("SEM011", "Lite version supports only one envelope", env_blocks[1].name)
    osc = osc_blocks[0]
    osc_props = collect(osc.assignments, {"source", "pitch", "start", "level"})
    src = required(osc_props, "source", osc.name).value
    if src.kind != "STRING" or not src.value:
        bad("SEM006", "source must be a non-empty quoted WAV path", src)
    pitch = required(osc_props, "pitch", osc.name)
    hz = pitch_to_hz(pitch)
    start = get_time(osc_props, "start", 0, 3600)
    lvl_a = osc_props.get("level")
    level = in_range(lvl_a, scalar(lvl_a, None, "level"), 0, 1, "level") if lvl_a else 1.0

    env_name = env_blocks[0].name.text if env_blocks else None
    env_props = collect(env_blocks[0].assignments, {"attack", "release"}) if env_blocks else {}
    attack = get_time(env_props, "attack", 0, 30)
    release = get_time(env_props, "release", 0, 30)
    preview = get_time(top, "preview_duration", 1, 30)
    if preview <= 0:
        bad("SEM007", "preview_duration must be greater than zero", top["preview_duration"].value)

    path = (root / src.value).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError:
        bad("SEM009", "source must be inside the project folder", src)
    if not path.is_file():
        bad("SEM009", f"source WAV not found: {src.value}", src)
    try:
        with wave.open(str(path), "rb") as wav:
            if wav.getnchannels() != 1 or wav.getcomptype() != "NONE":
                bad("SEM014", "only uncompressed mono WAV is supported", src)
            duration = wav.getnframes() / wav.getframerate()
    except (wave.Error, EOFError, OSError, ZeroDivisionError):
        bad("SEM014", "cannot read source as a PCM WAV", src)
    if start + 1 / hz > duration:
        bad("SEM010", "extraction time + one period is outside WAV duration", osc_props.get("start", pitch).value)

    return ValidatedPatch(patch.name.value, src.value, osc.name.text, env_name,
                          pitch.value.text, hz, start, level, attack, release, preview)


def describe_semantic(result: ValidatedPatch) -> str:
    return (f"Semantic analysis passed\nPatch: {result.patch}\nOscillator: {result.oscillator}"
            f"\nEnvelope: {result.envelope or '(none)'}\nSource: {result.source}"
            f"\nPitch: {result.pitch_expression}\nAll types, ranges, and WAV bounds are valid")
