"""Read the PCM samples needed to interpolate one source cycle."""
import math
import struct
import wave

from .errors import AudioGenerationError


def read_cycle(source, start_sec, frequency):
    try:
        with wave.open(str(source), "rb") as wav:
            if wav.getnchannels() != 1 or wav.getcomptype() != "NONE":
                raise AudioGenerationError("Input WAV must be mono integer PCM")
            width = wav.getsampwidth()
            rate = wav.getframerate()
            if width not in (1, 2, 3, 4) or rate <= 0:
                raise AudioGenerationError("Unsupported input WAV format")
            if frequency >= rate / 2:
                raise AudioGenerationError("frequency_hz must be below the input Nyquist frequency")
            start = start_sec * rate
            period = rate / frequency
            end = start + period
            total = wav.getnframes()
            if not math.isfinite(end) or end > total:
                raise AudioGenerationError("One period does not fit in the input WAV at start_sec")
            first = math.floor(start)
            last = min(total - 1, math.ceil(end))
            wav.setpos(first)
            raw = wav.readframes(last - first + 1)
    except FileNotFoundError as exc:
        raise AudioGenerationError(f"Source WAV is missing: {source}") from exc
    except (wave.Error, EOFError, OSError, struct.error) as exc:
        raise AudioGenerationError(f"Cannot read source WAV {source}: {exc}") from exc
    if len(raw) != (last - first + 1) * width:
        raise AudioGenerationError(f"Source WAV has truncated PCM data: {source}")
    if width == 1:
        samples = [byte - 128 for byte in raw]
    else:
        samples = [
            int.from_bytes(raw[i:i + width], "little", signed=True)
            for i in range(0, len(raw), width)
        ]
    return samples, start - first, period
