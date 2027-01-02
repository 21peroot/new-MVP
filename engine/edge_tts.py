"""Token-free Indonesian narration adapter using Microsoft Edge TTS."""
from __future__ import annotations

import asyncio
import os
import subprocess
from pathlib import Path


class EdgeTTSProvider:
    """Create a WAV narration from Edge TTS MP3 output."""

    def __init__(self) -> None:
        self.voice = os.getenv("EDGE_TTS_VOICE", "id-ID-GadisNeural")

    def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        transcript = text.strip()
        if not transcript:
            raise ValueError("TTS input text must not be empty")

        try:
            import edge_tts
        except ImportError as exc:
            raise RuntimeError(
                'Edge TTS is not installed. Install the project with the "tts" extra.'
            ) from exc

        selected_voice = self.voice
        # Project voice fields may contain legacy Gemini voice names. Only accept
        # explicit Edge voice IDs; otherwise use the configured Indonesian default.
        if voice and voice.startswith(("id-ID-", "en-US-")):
            selected_voice = voice

        output_path.parent.mkdir(parents=True, exist_ok=True)
        mp3_path = output_path.with_suffix(".edge-source.mp3")

        async def generate() -> None:
            communicate = edge_tts.Communicate(transcript, selected_voice)
            await communicate.save(str(mp3_path))

        try:
            asyncio.run(generate())
            if not mp3_path.is_file() or mp3_path.stat().st_size == 0:
                raise RuntimeError("Edge TTS returned an empty audio file")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(mp3_path), "-ar", "24000",
                    "-ac", "1", "-c:a", "pcm_s16le", str(output_path),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            if not output_path.is_file() or output_path.stat().st_size <= 44:
                raise RuntimeError("Edge TTS WAV conversion produced an empty file")
        except subprocess.CalledProcessError as exc:
            raise RuntimeError("FFmpeg could not convert Edge TTS audio to WAV") from exc
        finally:
            mp3_path.unlink(missing_ok=True)

        return output_path

    def synthesize_with_word_boundaries(self, text: str, voice: str, output_path: Path) -> list[dict[str, int | str]]:
        """Synthesize WAV audio and return Edge's own word-boundary timestamps."""
        transcript = text.strip()
        if not transcript:
            raise ValueError("TTS input text must not be empty")
        try:
            import edge_tts
        except ImportError as exc:
            raise RuntimeError('Edge TTS is not installed. Install the project with the "tts" extra.') from exc

        selected_voice = voice if voice and voice.startswith(("id-ID-", "en-US-")) else self.voice
        output_path.parent.mkdir(parents=True, exist_ok=True)
        mp3_path = output_path.with_suffix(".edge-source.mp3")
        boundaries: list[dict[str, int | str]] = []

        async def generate() -> None:
            communicate = edge_tts.Communicate(transcript, selected_voice)
            audio_parts: list[bytes] = []
            async for packet in communicate.stream():
                if packet.get("type") == "audio":
                    audio_parts.append(packet["data"])
                elif packet.get("type") == "WordBoundary":
                    boundaries.append({
                        "offset_ms": round(int(packet["offset"]) / 10000),
                        "duration_ms": round(int(packet["duration"]) / 10000),
                        "text": str(packet["text"]),
                    })
            mp3_path.write_bytes(b"".join(audio_parts))

        try:
            asyncio.run(generate())
            if not mp3_path.is_file() or mp3_path.stat().st_size == 0:
                raise RuntimeError("Edge TTS returned an empty audio stream")
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(mp3_path), "-ar", "24000", "-ac", "1",
                 "-c:a", "pcm_s16le", str(output_path)],
                check=True, capture_output=True, text=True,
            )
            if not output_path.is_file() or output_path.stat().st_size <= 44:
                raise RuntimeError("Edge TTS WAV conversion produced an empty file")
            if not boundaries:
                raise RuntimeError("Edge TTS did not return word-boundary metadata")
        except subprocess.CalledProcessError as exc:
            raise RuntimeError("FFmpeg could not convert Edge TTS audio to WAV") from exc
        finally:
            mp3_path.unlink(missing_ok=True)
        return boundaries
