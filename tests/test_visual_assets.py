from engine.visual_assets import plan_scene_layers


def test_story_scenes_receive_distinct_visual_layer_plans():
    cases = [
        ("scene-01-banjir", "Pembukaan banjir besar", "air bah flood"),
        ("scene-02-bahtera", "Bahtera berlayar", "wooden ark"),
        ("scene-03-panggilan", "Nabi Nuh memanggil putranya", "robed man calling son"),
        ("scene-04-pilihan", "Putra menuju gunung", "mountain slope"),
        ("scene-05-gelombang", "Gelombang memisahkan", "ocean wave"),
        ("scene-06-judi", "Bahtera berlabuh di Judi", "dawn after flood"),
    ]
    roles = []
    for scene_id, brief, prompt in cases:
        layers = plan_scene_layers(scene_id, brief, prompt)
        assert len(layers) == 2
        assert all("no text" in layer.prompt.lower() for layer in layers)
        roles.append(tuple(layer.role for layer in layers))
    assert len(set(roles)) == len(cases)


def test_prophet_representation_layer_is_back_view_only():
    layers = plan_scene_layers("scene-03-panggilan", "Panggilan Nabi Nuh", "elderly robed figure")
    subject = next(layer for layer in layers if layer.role == "robed-back-silhouette")
    assert "strictly back view" in subject.prompt
    assert "face fully hidden" in subject.prompt
    assert subject.blend_mode == "screen"
