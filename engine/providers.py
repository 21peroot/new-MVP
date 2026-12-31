"""Provider contracts and safe local fallbacks.

External AI image providers are intentionally adapter-based. A provider is not
considered active until credentials, billing, terms, and a real integration test
have been configured by the operator.
"""
from __future__ import annotations
from pathlib import Path
from typing import Protocol

class VisualProvider(Protocol):
    def generate(self, prompt: str, output_path: Path) -> Path: ...

class TTSProvider(Protocol):
    def synthesize(self, text: str, voice: str, output_path: Path) -> Path: ...

class LocalVisualProvider:
    """Signals that a visual must be supplied by an approved asset or procedural scene."""
    def generate(self, prompt: str, output_path: Path) -> Path:
        raise RuntimeError("No AI visual provider configured. Add an approved asset or configure a provider adapter.")

class EdgeTTSProvider:
    """Optional Microsoft Edge TTS adapter; requires the 'tts' extra and network access."""
    def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        try:
            import asyncio
            import edge_tts
        except ImportError as exc:
            raise RuntimeError("Install optional TTS dependencies: pip install '.[tts]'") from exc
        async def run():
            communicate = edge_tts.Communicate(text=text, voice=voice)
            await communicate.save(str(output_path))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        asyncio.run(run())
        return output_path
