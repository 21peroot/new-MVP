"""Configurable provider adapters.

The default AI adapter speaks an OpenAI-compatible Chat Completions and Images API.
No provider is called unless credentials and model names are configured explicitly.
"""
from __future__ import annotations
import base64
import json
import os
from pathlib import Path
from typing import Protocol
from urllib.request import Request, urlopen

class VisualProvider(Protocol):
    def generate(self, prompt: str, output_path: Path) -> Path: ...

class TTSProvider(Protocol):
    def synthesize(self, text: str, voice: str, output_path: Path) -> Path: ...

class OpenAICompatibleProvider:
    def __init__(self):
        self.base_url = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.api_key = os.getenv("AI_API_KEY", "")
        self.text_model = os.getenv("AI_TEXT_MODEL", "")
        self.image_model = os.getenv("AI_IMAGE_MODEL", "")

    def _post(self, endpoint: str, payload: dict) -> dict:
        if not self.api_key:
            raise RuntimeError("AI_API_KEY is not configured")
        request = Request(self.base_url + endpoint, data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST")
        try:
            with urlopen(request, timeout=180) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise RuntimeError(f"AI provider request failed at {endpoint}: {exc}") from exc

    def _chat_json(self, system_prompt: str, user_prompt: str) -> dict:
        if not self.text_model:
            raise RuntimeError("AI_TEXT_MODEL is not configured")
        result = self._post("/chat/completions", {
            "model": self.text_model,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system_prompt},
                         {"role": "user", "content": user_prompt}],
            "temperature": 0.4,
        })
        try:
            return json.loads(result["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise RuntimeError("AI text response was not valid JSON") from exc

    def generate_ideas(self, pillar: str, count: int = 10):
        from .ideas import IdeaBatch
        result = self._chat_json(
            "You are a creative producer for an Indonesian knowledge video channel. Return JSON "
            "with an ideas array. Every item needs title, pillar, hook, angle, researchability, "
            "why_it_may_interest_viewers. Avoid clickbait and claims that cannot be researched.",
            f"Generate {count} distinct short-video topic ideas for the pillar: {pillar}. "
            "Target Indonesian viewers. Prefer surprising but verifiable topics.")
        return IdeaBatch.model_validate(result)

    def research(self, topic: str):
        from .research import ResearchPacket
        result = self._chat_json(
            "You are a careful research assistant. Return JSON with topic and claims. Each claim "
            "must include claim_id, text, sources; each source must include title, publisher, url, "
            "accessed_at, support_note. Never invent a source. If evidence is uncertain, say so. "
            "Do not mark claims verified.",
            f"Research this topic for a short Indonesian educational video: {topic}. "
            "Return at least 4 factual claims with traceable primary or authoritative sources.")
        for claim in result.get("claims", []):
            claim["verification_status"] = "needs_review"
        return ResearchPacket.model_validate(result)

    def generate_script(self, research, target_duration_seconds: int = 45):
        from .script import ScriptDraft
        claims = [claim.model_dump(mode="json") for claim in research.claims]
        result = self._chat_json(
            "Write a concise, engaging Indonesian short-video script. Return JSON with title, "
            "language, target_duration_seconds, sections. Each section has section (hook/body/closing), "
            "narration, claim_ids, visual_direction. Do not add unsupported facts. The script must "
            "reference only supplied claim IDs.",
            f"Target duration: {target_duration_seconds} seconds. Research packet: "
            f"{json.dumps({'topic': research.topic, 'claims': claims}, ensure_ascii=False)}")
        result["approval_status"] = "pending"
        result["target_duration_seconds"] = target_duration_seconds
        return ScriptDraft.model_validate(result)

    def generate(self, prompt: str, output_path: Path) -> Path:
        if not self.image_model:
            raise RuntimeError("AI_IMAGE_MODEL is not configured")
        result = self._post("/images/generations", {
            "model": self.image_model, "prompt": prompt, "size": "1024x1536", "n": 1})
        data = result.get("data", [{}])[0]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if data.get("b64_json"):
            output_path.write_bytes(base64.b64decode(data["b64_json"]))
        elif data.get("url"):
            with urlopen(data["url"], timeout=180) as response:
                output_path.write_bytes(response.read())
        else:
            raise RuntimeError("Image provider returned neither b64_json nor url")
        return output_path

class EdgeTTSProvider:
    """Optional Edge TTS adapter; requires the 'tts' extra and network access."""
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
