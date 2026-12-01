"""Render a validated Wave2Synth Lite IR v1 document."""
import math
from pathlib import Path, PureWindowsPath
import struct
import wave

from .errors import AudioGenerationError
from .wav_reader import read_cycle
from .wavetable import TABLE_SIZE, build_wavetable

SAMPLE_RATE = 44100


def _number(ir, field, lower, upper=math.inf):
    value = ir.get(field)
    if (type(value) not in (float, int) or not lower <= value <= upper
            or value == math.inf):
        raise AudioGenerationError(f"Invalid IR field: {field}")
    return value


def _preview(table, frequency, level, attack, note_off, release, frames):
    release_start = min(note_off / attack, 1.0) if attack else 1.0
    phase_step = frequency * TABLE_SIZE / SAMPLE_RATE
    for index in range(frames):
        time = index / SAMPLE_RATE
        if time < note_off:
            gain = min(time / attack, 1.0) if attack else 1.0
        else:
            gain = release_start * max(0.0, 1.0 - (time - note_off) / release) if release else 0.0
        phase = (index * phase_step) % TABLE_SIZE
        left = int(phase)
        fraction = phase - left
        sample = table[left] * (1 - fraction) + table[(left + 1) % TABLE_SIZE] * fraction
        yield sample * level * gain


def _write_wav(path, samples):
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        chunk = bytearray()
        for sample in samples:
            chunk.extend(struct.pack("<h", round(sample * 32767)))
            if len(chunk) == 8192:
                wav.writeframes(chunk)
                chunk.clear()
        if chunk:
            wav.writeframes(chunk)


def generate_audio(ir: dict, project_root: str, output_dir: str) -> dict:
    """Return absolute wavetable_path and preview_path strings, or raise AudioGenerationError."""
    for key, expected in (("ir_version", 1), ("wavetable_size", TABLE_SIZE),
                          ("output_sample_rate_hz", SAMPLE_RATE)):
        if type(ir.get(key)) is not int or ir[key] != expected:
            raise AudioGenerationError(f"{key} must be {expected}")
    patch = ir.get("patch")
    if (not isinstance(patch, str) or not patch.strip()
            or any(c in '<>:"/\\|?*' or ord(c) < 32 for c in patch)):
        raise AudioGenerationError("patch must be a valid filename component")
    source = ir.get("source")
    if (not isinstance(source, str) or not source or "\x00" in source
            or Path(source).is_absolute() or PureWindowsPath(source).drive):
        raise AudioGenerationError("source must be a project-root-relative WAV path")
    root = Path(project_root).resolve()
    source_path = (root / source).resolve()
    if not source_path.is_relative_to(root):
        raise AudioGenerationError("source must stay within project_root")
    frequency = _number(ir, "frequency_hz", 0, SAMPLE_RATE / 2)
    if not 0 < frequency < SAMPLE_RATE / 2:
        raise AudioGenerationError("frequency_hz must be positive and below the output Nyquist frequency")
    start = _number(ir, "start_sec", 0)
    level = _number(ir, "level", 0, 1)
    attack = _number(ir, "attack_sec", 0)
    note_off = _number(ir, "preview_duration_sec", 0)
    release = _number(ir, "release_sec", 0)
    duration_frames = (note_off + release) * SAMPLE_RATE
    if not 0 <= duration_frames <= (0xFFFFFFFF - 36) // 2:
        raise AudioGenerationError("Preview duration exceeds the 16-bit WAV size limit")

    table = build_wavetable(*read_cycle(source_path, start, frequency))
    directory = Path(output_dir).resolve()
    wavetable_path = directory / f"{patch}_wavetable.wav"
    preview_path = directory / f"{patch}_preview.wav"
    if source_path in (wavetable_path.resolve(), preview_path.resolve()):
        raise AudioGenerationError("Output files must not overwrite the source WAV")
    try:
        directory.mkdir(parents=True, exist_ok=True)
        _write_wav(wavetable_path, table)
        samples = _preview(table, frequency, level, attack, note_off, release, round(duration_frames))
        _write_wav(preview_path, samples)
    except OSError as exc:
        raise AudioGenerationError(f"Cannot write WAV outputs in {directory}: {exc}") from exc
    return {"wavetable_path": str(wavetable_path), "preview_path": str(preview_path)}
