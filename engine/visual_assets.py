"""Scene-aware planning for layered AI still assets used by Remotion motion graphics.

The image model creates reusable still layers; Remotion owns timing, camera movement,
parallax, atmosphere, transitions, and typography. No video-generation API is called here.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib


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


def _scene_kind(scene_id: str, brief: str, prompt: str) -> str:
    text = f"{scene_id} {brief} {prompt}".lower()
    groups = (
        ("dawn", ("judi", "surut", "fajar", "dawn", "sunrise", "tenang", "berlabuh")),
        ("wave", ("gelombang", "ombak", "wave", "tsunami", "memisahkan")),
        ("mountain", ("gunung", "mountain", "bukit", "climb", "slope")),
        ("call", ("panggil", "putra", "son", "calling", "robed", "silhouette")),
        ("ark", ("bahtera", "kapal", "ark", "sailing", "berlayar")),
        ("flood", ("banjir", "air bah", "flood", "hujan", "storm")),
    )
    for kind, keywords in groups:
        if any(keyword in text for keyword in keywords):
            return kind
    return "general"


def plan_scene_layers(scene_id: str, brief: str, prompt: str) -> list[LayerPlan]:
    """Return two story-aware overlays; all subjects remain anonymous and reverent."""
    kind = _scene_kind(scene_id, brief, prompt)
    common = (
        "Vertical 9:16 cinematic visual element for a historical documentary, "
        "isolated against a perfectly pure black background for screen compositing, "
        "high detail, strong readable silhouette, realistic lighting, no text, no logo, "
        "no watermark. Keep the complete subject inside frame."
    )
    plans = {
        "flood": [
            LayerPlan("storm-lightning", f"Layer asset: branching distant lightning inside dense dramatic storm clouds. {common}", "drift", .72, "screen", 0, 0, 100, 72, 4),
            LayerPlan("foreground-rain-spray", f"Layer asset: illuminated rain streaks and fine ocean spray, no horizon or landscape. {common}", "rise", .58, "screen", 0, 0, 100, 100, 6),
        ],
        "ark": [
            LayerPlan("ark-subject", f"Layer asset: a majestic ancient wooden ark in three-quarter side view, detailed timber construction, no people, isolated object. {common}", "sway", .96, "screen", 4, 26, 92, 55, 3),
            LayerPlan("wave-spray", f"Layer asset: bright foamy wave crests and water spray, no boat, no landscape. {common}", "rise", .66, "screen", 0, 52, 100, 48, 5),
        ],
        "call": [
            LayerPlan("robed-back-silhouette", f"Layer asset: a dignified elderly person in modest ancient robes, strictly back view, face fully hidden, anonymous silhouette, no identifiable facial features. {common}", "sway", .9, "screen", 5, 25, 55, 72, 4),
            LayerPlan("towering-wave-spray", f"Layer asset: immense luminous curling wave crest and sea spray, no people, no vessel. {common}", "rise", .72, "screen", 30, 24, 70, 76, 5),
        ],
        "mountain": [
            LayerPlan("distant-robed-figure", f"Layer asset: tiny anonymous young adult figure in modest ancient robes, strictly seen from behind, climbing silhouette, face not visible. {common}", "drift", .86, "screen", 48, 28, 40, 68, 4),
            LayerPlan("storm-mist", f"Layer asset: windblown illuminated mist, rain haze and drifting cloud wisps, no subjects. {common}", "drift", .5, "screen", 0, 0, 100, 100, 6),
        ],
        "wave": [
            LayerPlan("wave-crest", f"Layer asset: monumental curling ocean wave crest with detailed foamy texture, no people, no boat. {common}", "sway", .88, "screen", 8, 16, 100, 82, 3),
            LayerPlan("sea-spray", f"Layer asset: fine bright water droplets, mist and foam spray, no horizon. {common}", "rise", .62, "screen", 0, 0, 100, 100, 6),
        ],
        "dawn": [
            LayerPlan("dawn-rays", f"Layer asset: warm golden dawn rays breaking through layered clouds, no sun disk, no landscape. {common}", "drift", .62, "screen", 0, 0, 100, 80, 4),
            LayerPlan("morning-mist", f"Layer asset: soft luminous morning mist and delicate floating moisture, no subjects. {common}", "rise", .4, "screen", 0, 20, 100, 80, 6),
        ],
        "general": [
            LayerPlan("story-subject", f"Layer asset: one clear focal object matching this scene: {brief}. Isolated, no extra scenery. {common}", "drift", .9, "screen", 8, 18, 84, 72, 3),
            LayerPlan("atmospheric-detail", f"Layer asset: cinematic atmospheric particles, mist and subtle light rays suitable for: {brief}. No subjects. {common}", "rise", .48, "screen", 0, 0, 100, 100, 6),
        ],
    }
    return plans[kind]


def prompt_digest(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:14]
