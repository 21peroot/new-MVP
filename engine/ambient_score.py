"""Generate an original, low-intensity ambient underscore for documentary scenes."""
from __future__ import annotations

import math
import wave
from array import array
from pathlib import Path


def write_ambient_score(output: Path, duration_seconds: float, sample_rate: int = 24000) -> Path:
    """Write a calm, original stereo pad score with a slow four-chord progression."""
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be positive")
    if sample_rate < 8000:
        raise ValueError("sample_rate must be at least 8000 Hz")

    chords = (
        (146.83, 174.61, 220.00, 293.66),  # D minor
        (116.54, 146.83, 174.61, 233.08),  # B-flat
        (130.81, 164.81, 196.00, 261.63),  # F
        (130.81, 164.81, 196.00, 261.63),  # C sus colour, resolved gently
    )
    total = max(1, round(duration_seconds * sample_rate))
    segment = max(1, total // len(chords))
    samples = array("h")

    for n in range(total):
        t = n / sample_rate
        chord_index = min(len(chords) - 1, n // segment)
        local = (n - chord_index * segment) / sample_rate
        chord = chords[chord_index]
        blend = min(1.0, local / 1.8, max(0.0, (duration_seconds - t) / 2.2))
        pad = 0.0
        for voice_index, frequency in enumerate(chord):
            phase = 2 * math.pi * frequency * t
            slow_detune = math.sin(2 * math.pi * 0.07 * t + voice_index) * 0.8
            pad += math.sin(phase + slow_detune) * (0.28 / (voice_index + 1))
        sub = math.sin(2 * math.pi * (chord[0] / 2) * t) * 0.11
        shimmer = math.sin(2 * math.pi * chord[3] * 2 * t) * 0.025
        swell = 0.78 + 0.22 * math.sin(2 * math.pi * 0.045 * t)
        fade_in = min(1.0, t / 2.5)
        fade_out = min(1.0, max(0.0, (duration_seconds - t) / 3.0))
        value = (pad * blend + sub + shimmer) * swell * fade_in * fade_out * 0.16
        left = int(max(-1.0, min(1.0, value * (0.98 + 0.02 * math.sin(t * 0.31)))) * 32767)
        right = int(max(-1.0, min(1.0, value * (0.98 + 0.02 * math.cos(t * 0.29)))) * 32767)
        samples.append(left)
        samples.append(right)

    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(samples.tobytes())
    return output
