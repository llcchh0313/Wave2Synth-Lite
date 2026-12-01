"""Lower typed SynthIR settings to the exact audio-team JSON contract."""
from .semantic import ValidatedPatch


def generate_ir(p: ValidatedPatch) -> dict:
    # Backend's agreed version-1 interface. Do not rename fields without coordination.
    return {
        "ir_version": 1,
        "patch": p.patch,
        "source": p.source,
        "frequency_hz": p.frequency_hz,
        "start_sec": p.start_sec,
        "level": p.level,
        "attack_sec": p.attack_sec,
        "release_sec": p.release_sec,
        "preview_duration_sec": p.preview_duration_sec,
        "wavetable_size": 2048,
        "output_sample_rate_hz": 44100,
    }
