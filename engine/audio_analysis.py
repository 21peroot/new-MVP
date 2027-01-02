from __future__ import annotations

import math
import subprocess
from array import array
from pathlib import Path
import sys


def spectrum_from_samples(samples: list[int], sample_rate: int, fps: int, bands: int = 24) -> list[list[float]]:
    """Return deterministic logarithmic frequency-band levels for each video frame."""
    if sample_rate <= 0 or fps <= 0 or bands <= 0:
        raise ValueError("sample_rate, fps and bands must be positive")
    if not samples:
        return []
    window_size = 256
    hop = max(1, round(sample_rate / fps))
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (window_size - 1)) for i in range(window_size)]
    window_sum = sum(window)
    frequencies = [
        90 * ((min(9000, sample_rate / 2 - 1) / 90) ** (index / max(1, bands - 1)))
        for index in range(bands)
    ]
    bins = [max(1, min(window_size // 2 - 1, round(freq * window_size / sample_rate))) for freq in frequencies]
    coefficients = [
        (
            [window[n] * math.cos(2 * math.pi * k * n / window_size) for n in range(window_size)],
            [window[n] * math.sin(2 * math.pi * k * n / window_size) for n in range(window_size)],
        )
        for k in bins
    ]
    frames: list[list[float]] = []
    for frame_start in range(0, len(samples), hop):
        start = max(0, frame_start - window_size // 2)
        segment = samples[start:start + window_size]
        if len(segment) < window_size:
            segment = segment + [0] * (window_size - len(segment))
        values: list[float] = []
        for cos_weights, sin_weights in coefficients:
            real = sum(sample * weight for sample, weight in zip(segment, cos_weights))
            imag = sum(sample * weight for sample, weight in zip(segment, sin_weights))
            magnitude = math.sqrt(real * real + imag * imag) / (window_sum * 32768)
            values.append(round(min(1.0, magnitude * 5.0), 4))
        frames.append(values)
    return frames


def analyze_audio_spectrum(audio_path: Path, fps: int, bands: int = 24) -> list[list[float]]:
    """Decode narration to mono PCM and calculate its per-frame frequency spectrum."""
    result = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(audio_path), "-f", "s16le",
            "-ac", "1", "-ar", "24000", "pipe:1",
        ],
        check=True,
        capture_output=True,
    )
    pcm = array("h")
    pcm.frombytes(result.stdout[: len(result.stdout) - (len(result.stdout) % 2)])
    if sys.byteorder != "little":
        pcm.byteswap()
    return spectrum_from_samples(pcm.tolist(), 24000, fps, bands)
