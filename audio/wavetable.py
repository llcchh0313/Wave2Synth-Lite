"""Resample and normalize a source cycle."""
from .errors import AudioGenerationError

TABLE_SIZE = 2048


def build_wavetable(samples, start, period):
    table = []
    for index in range(TABLE_SIZE):
        position = start + index * period / TABLE_SIZE
        left = int(position)
        fraction = position - left
        right = min(left + 1, len(samples) - 1)
        table.append(samples[left] * (1 - fraction) + samples[right] * fraction)
    peak = max(map(abs, table))
    if peak == 0:
        raise AudioGenerationError("Extracted cycle is silent and cannot be normalized")
    return [sample / peak for sample in table]
