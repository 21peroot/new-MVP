"""Reusable semantic planning for layered cinematic still assets.

Scene intent controls the composition; keyword presets are optional hints, never a
closed list of supported story types. Remotion supplies motion and camera language.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from typing import Any


@dataclass(frozen=True)
class LayerPlan:
    role: str
    prompt: str
    movement: str
    opacity: float = 1.0
    blend_mode: str = "screen"
    x: float = 0
    y: float = 0
    width: float = 100
    height: float = 100
    z_index: int = 3


def _clean(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return ", ".join(str(item).strip() for item in value if str(item).strip())
    return str(value).strip()


def plan_scene_layers(
    scene_id: str,
    brief: str,
    prompt: str,
    intent: dict[str, Any] | None = None,
) -> list[LayerPlan]:
    """Build a variable-depth composition from structured scene intent.

    The three-argument API remains compatible. New projects can supply subject,
    environment, action, mood, time_of_day, weather, supporting_elements and
    visual_constraints to control the generated layers without adding scene types.
    """
    data = intent or {}
    subject = _clean(data.get("subject")) or brief.strip()
    environment = _clean(data.get("environment")) or "environment that naturally supports: " + brief
    action = _clean(data.get("action")) or prompt.strip()
    mood = _clean(data.get("mood")) or "cinematic, emotionally legible"
    time_of_day = _clean(data.get("time_of_day"))
    weather = _clean(data.get("weather"))
    supports = data.get("supporting_elements") or []
    constraints = data.get("visual_constraints") or []
    if isinstance(supports, str):
        supports = [supports]
    if isinstance(constraints, str):
        constraints = [constraints]

    combined = " ".join((scene_id, brief, prompt, subject, _clean(constraints))).lower()
    if any(term in combined for term in ("nabi nuh", "prophet nuh", "prophet noah")):
        constraints = list(constraints) + [
            "depict the prophet only from behind or as an anonymous silhouette",
            "face must never be visible, including reflections or shadows",
        ]

    common = (
        "Vertical 9:16 cinematic documentary visual, coherent realistic art direction, "
        "clear depth separation, physically plausible lighting, no text, no lettering, "
        "no logo, no watermark. "
        f"Mood: {mood}. "
        + (f"Time: {time_of_day}. " if time_of_day else "")
        + (f"Weather: {weather}. " if weather else "")
        + ("Constraints: " + "; ".join(map(str, constraints)) + ". " if constraints else "")
    )
    plans: list[LayerPlan] = [
        LayerPlan(
            "environment",
            f"Create a full-bleed environment/background plate filling the entire 9:16 frame: {environment}. Establish location, "
            f"scale and atmospheric perspective; no dominant foreground subject and no empty margins. {common}",
            "cloud_drift" if weather else "drift", .9, "normal", 0, 0, 100, 100, 1,
        ),
        LayerPlan(
            "focal-subject",
            f"Create the single focal subject: {subject}. Depict this story action: {action}. "
            f"Keep subject visually distinct and fully inside frame. Isolated cutout source on a perfectly uniform pure black background, no cast shadow, no scenery, no gradient. {common}",
            "sway", .98, "normal", 5, 12, 90, 82, 3,
        ),
    ]
    for index, element in enumerate(supports):
        description = _clean(element)
        if not description:
            continue
        plans.append(LayerPlan(
            f"support-{index + 1}",
            f"Create a supporting story element: {description}. Complement, do not compete "
            f"with the focal subject. Isolated cutout source on a perfectly uniform pure black background, no cast shadow, no scenery, no gradient. {common}",
            "drift", .88, "screen", 0, 0, 100, 100, 4 + index,
        ))
    plans.extend([
        LayerPlan(
            "atmosphere",
            f"Create isolated atmospheric depth only: volumetric haze, fine particles and subtle "
            f"light interaction appropriate to {environment} and {mood}; no people or objects, pure black background for screen compositing. {common}",
            "rise", .42, "screen", 0, 0, 100, 100, 8,
        ),
        LayerPlan(
            "foreground-depth",
            f"Create a restrained foreground framing layer that reinforces depth in "
            f"{environment}, with no focal subject and no text. Isolated edge framing on a perfectly uniform pure black background, no gradient. {common}",
            "drift", .52, "screen", 0, 62, 100, 38, 9,
        ),
    ])
    return plans


def prompt_digest(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:14]
