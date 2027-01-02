from engine.visual_assets import plan_scene_layers


def test_legacy_story_scenes_receive_distinct_layer_plans():
    cases = [
        ("scene-01-banjir", "Pembukaan banjir besar", "air bah flood"),
        ("scene-02-bahtera", "Bahtera berlayar", "wooden ark"),
        ("scene-03-panggilan", "Nabi Nuh memanggil putranya", "robed man calling son"),
        ("scene-04-pilihan", "Putra menuju gunung", "mountain slope"),
        ("scene-05-gelombang", "Gelombang memisahkan", "ocean wave"),
        ("scene-06-judi", "Bahtera berlabuh di Judi", "dawn after flood"),
    ]
    signatures = []
    for scene_id, brief, prompt in cases:
        layers = plan_scene_layers(scene_id, brief, prompt)
        assert len(layers) >= 4
        assert len({layer.role for layer in layers}) == len(layers)
        assert all("no text" in layer.prompt.lower() for layer in layers)
        signatures.append(tuple(layer.role for layer in layers))
    assert len(set(signatures)) == 1  # generic composition, not six hard-coded templates


def test_structured_intent_adds_variable_support_layers():
    layers = plan_scene_layers(
        "night-market",
        "A merchant closes a lantern stall",
        "A quiet closing moment in a crowded night market",
        {
            "subject": "merchant folding a patterned canopy",
            "environment": "dense old-city night market",
            "action": "folding the stall canopy",
            "mood": "intimate and reflective",
            "time_of_day": "blue hour",
            "weather": "light drizzle",
            "supporting_elements": ["warm paper lanterns", "wet cobblestone reflections"],
            "visual_constraints": ["no visible brand marks"],
        },
    )
    assert [layer.role for layer in layers] == [
        "environment", "focal-subject", "support-1", "support-2",
        "atmosphere", "foreground-depth",
    ]
    assert "merchant folding" in layers[1].prompt
    assert "warm paper lanterns" in layers[2].prompt
    assert "blue hour" in layers[0].prompt


def test_unseen_genres_work_without_keyword_presets():
    cases = [
        ("city", "Futuristic city skyline", "neon traffic"),
        ("forest", "Botanical research in rainforest", "scientist studies leaves"),
        ("interior", "Two people discuss a letter", "quiet candlelit room"),
        ("object", "Antique compass on a desk", "macro product detail"),
        ("desert", "Caravan crossing dunes", "wind over sand"),
    ]
    for scene_id, brief, prompt in cases:
        layers = plan_scene_layers(scene_id, brief, prompt)
        assert {layer.role for layer in layers} == {
            "environment", "focal-subject", "atmosphere", "foreground-depth"
        }
        assert brief in layers[1].prompt


def test_prophet_representation_constraints_are_preserved():
    layers = plan_scene_layers(
        "scene-03-panggilan", "Nabi Nuh memanggil putranya", "elderly robed figure"
    )
    subject = next(layer for layer in layers if layer.role == "focal-subject")
    assert "face must never be visible" in subject.prompt
    assert "only from behind" in subject.prompt


def test_environment_plate_and_overlay_prompts_are_compositing_compatible():
    layers = plan_scene_layers(
        "layer-test", "A lone ship at sea", "The ship moves through storm waves",
        {
            "subject": "a wooden ship",
            "environment": "open ocean",
            "action": "sailing through waves",
            "supporting_elements": ["foam spray"],
            "weather": "storm",
        },
    )
    by_role = {layer.role: layer for layer in layers}
    assert "full-bleed" in by_role["environment"].prompt
    assert "no empty margins" in by_role["environment"].prompt
    assert "pure black background" in by_role["focal-subject"].prompt
    assert "pure black background" in by_role["support-1"].prompt
    assert "pure black background" in by_role["atmosphere"].prompt
    assert by_role["focal-subject"].blend_mode == "normal"
    assert by_role["support-1"].blend_mode == "screen"
