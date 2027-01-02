from __future__ import annotations
import json
import os
import shutil
import subprocess
from pathlib import Path
import typer
from rich import print
from .models import NarrationCue, Project
from .storage import ensure_project_dirs, write_json, sha256_file
from .state import StateStore
from .qc import run_qc
from .orchestrator import prepare_project
from .storage_cli import app as storage_app

app = typer.Typer(help="Cloud video production engine")
app.add_typer(storage_app, name="storage")
ROOT = Path(os.getenv("VIDEO_ENGINE_ROOT", Path.cwd())).resolve()

def load_project(path: Path) -> Project:
    return Project.model_validate_json(path.read_text(encoding="utf-8"))

@app.command()
def ideas(pillar: str = typer.Option("sains dan alam semesta"),
          count: int = typer.Option(10),
          output: Path = typer.Option(Path("storage/ideas/ideas.json"))):
    """Generate candidate video topics for manual selection."""
    from .providers import GeminiTextProvider
    batch = GeminiTextProvider().generate_ideas(pillar, count)
    write_json(output, batch.model_dump(mode="json"))
    print(f"[green]Idea batch created:[/green] {output}")
    print("Choose a topic manually before beginning research.")

@app.command()
def research(topic: str, output: Path = typer.Option(Path("storage/research/research.json"))):
    """Generate a sourced research draft; every claim remains unverified pending human review."""
    from .providers import GeminiTextProvider
    packet = GeminiTextProvider().research(topic)
    write_json(output, packet.model_dump(mode="json"))
    print(f"[green]Research draft created:[/green] {output}")
    print("Review every source and claim; AI-generated references are not automatically trusted.")

@app.command()
def verify_research(research_file: Path = typer.Argument(..., exists=True, readable=True),
                    claim_id: str = typer.Argument(...),
                    reviewer_note: str = typer.Option(...)):
    """Mark one claim verified after a human has checked its cited evidence."""
    data = json.loads(research_file.read_text(encoding="utf-8"))
    claim = next((item for item in data.get("claims", []) if item.get("claim_id") == claim_id), None)
    if claim is None:
        raise typer.BadParameter(f"Unknown claim ID: {claim_id}")
    if not claim.get("sources"):
        raise typer.BadParameter("A claim without sources cannot be verified")
    claim["verification_status"] = "verified"
    claim["reviewer_note"] = reviewer_note
    write_json(research_file, data)
    print(f"[green]Claim verified:[/green] {claim_id}")

@app.command()
def generate_script(research_file: Path = typer.Argument(..., exists=True, readable=True),
                    output: Path = typer.Option(Path("storage/scripts/script.json")),
                    duration: int = typer.Option(45)):
    """Generate an Indonesian script draft from a research packet."""
    from .providers import GeminiTextProvider
    from .research import ResearchPacket
    packet = ResearchPacket.model_validate_json(research_file.read_text(encoding="utf-8"))
    draft = GeminiTextProvider().generate_script(packet, duration)
    write_json(output, draft.model_dump(mode="json"))
    print(f"[green]Script draft created:[/green] {output}")
    print("Script approval remains pending. Verify research claims before approval.")

@app.command()
def approve_script(script_file: Path = typer.Argument(..., exists=True, readable=True),
                   research_file: Path = typer.Option(..., exists=True, readable=True)):
    """Approve a script only after its claims have been verified against the research packet."""
    from .research import ResearchPacket
    from .script import ScriptDraft, validate_script_sources
    packet = ResearchPacket.model_validate_json(research_file.read_text(encoding="utf-8"))
    draft = ScriptDraft.model_validate_json(script_file.read_text(encoding="utf-8"))
    validate_script_sources(draft, packet)
    data = draft.model_dump(mode="json")
    data["approval_status"] = "approved"
    write_json(script_file, data)
    print(f"[green]Script approved:[/green] {script_file}")

@app.command()
def compile_storyboard(script_file: Path = typer.Argument(..., exists=True, readable=True),
                       project_id: str = typer.Option(...),
                       output: Path = typer.Option(Path("storage/storyboard-project.json"))):
    """Compile an approved script into timed scenes and a project JSON."""
    from .script import ScriptDraft
    from .storyboard import compile_storyboard as compile_script
    draft = ScriptDraft.model_validate_json(script_file.read_text(encoding="utf-8"))
    project = compile_script(draft, project_id)
    write_json(output, project.model_dump(mode="json"))
    print(f"[green]Storyboard project created:[/green] {output}")
    print(f"Total frames: {project.total_frames}")

@app.command()
def generate_visual(prompt: str, output: Path = typer.Option(Path("public/ai/scene.png"))):
    """Generate one AI visual using the configured image provider."""
    from .providers import FreeFirstImageRouter
    path = FreeFirstImageRouter().generate(prompt, output)
    print(f"[green]Visual generated:[/green] {path}")
    print("Use the path relative to public/ as visual.media_path in the scene JSON.")


@app.command()
def generate_video(prompt: str, output: Path = typer.Option(Path("public/ai/scene.mp4")),
                   provider: str = typer.Option("kling", help="kling or runway"),
                   image_url: str = typer.Option("", help="Public image URL required by Runway"),
                   duration: int = typer.Option(5, min=2, max=15)):
    """Generate a paid cinematic scene; explicit provider and spend opt-in are required."""
    if provider == "kling":
        if duration < 5 or duration > 15:
            raise typer.BadParameter("Kling duration must be between 5 and 15 seconds for this engine")
        from .providers import KlingVideoProvider
        path = KlingVideoProvider().generate(prompt, output, duration)
    elif provider == "runway":
        if not image_url:
            raise typer.BadParameter("--image-url is required for Runway image-to-video")
        if duration < 2 or duration > 10:
            raise typer.BadParameter("Runway image-to-video duration must be 2 to 10 seconds")
        from .providers import RunwayVideoProvider
        path = RunwayVideoProvider().generate(image_url, prompt, output, duration)
    else:
        raise typer.BadParameter("Provider must be kling or runway")
    print(f"[green]Video generated:[/green] {path}")


@app.command()
def generate_presenter(script: str, output: Path = typer.Option(Path("public/ai/presenter.mp4")),
                       avatar_id: str = typer.Option(""), voice_id: str = typer.Option("")):
    """Generate a HeyGen avatar presenter video; requires explicit paid-generation opt-in."""
    from .providers import HeyGenAvatarProvider
    path = HeyGenAvatarProvider().generate(script, output, avatar_id or None, voice_id or None)
    print(f"[green]Presenter video generated:[/green] {path}")

@app.command()
def validate(project: Path = typer.Argument(..., exists=True, readable=True)):
    """Validate project schema, script approval, and scene timing."""
    item = load_project(project)
    print(f"[green]Valid[/green] {item.project_id}: {len(item.scenes)} scenes, {item.timeline_frames} effective frames ({item.timeline_frames/item.output.fps:.2f}s)")

@app.command()
def prepare(project: Path = typer.Argument(..., exists=True, readable=True),
            storage: Path = typer.Option(Path("storage"))):
    """Compile storyboard and scene-level subtitle draft."""
    print(json.dumps(prepare_project(load_project(project), storage), indent=2))

def _public_file(relative_path: str) -> Path:
    """Resolve a Remotion staticFile path safely beneath the repository public/ folder."""
    clean = relative_path.replace("\\", "/").lstrip("/")
    if clean.startswith("public/"):
        clean = clean[7:]
    target = (ROOT / "public" / clean).resolve()
    public_root = (ROOT / "public").resolve()
    if target != public_root and public_root not in target.parents:
        raise ValueError(f"Media path escapes public/: {relative_path}")
    return target


def _prepare_visuals(item: Project, project_id: str, storage: Path) -> list[str]:
    """Resolve base visuals and scene-aware AI layers, reusing every cached asset."""
    warnings: list[str] = []
    from .providers import FreeFirstImageRouter
    from .visual_assets import plan_scene_layers, prompt_digest

    router = None
    background_remover = None
    cutouts_enabled = os.getenv("CLOUDFLARE_ENABLE_BACKGROUND_REMOVAL", "false").lower() == "true"
    generated_count = 0
    max_assets = max(0, int(os.getenv("MAX_LAYERED_AI_ASSETS", "42")))
    raster_tag = (
        f"Requested raster: {os.getenv('IMAGE_GENERATION_WIDTH', '576')}x"
        f"{os.getenv('IMAGE_GENERATION_HEIGHT', '1024')} pixels."
    )

    def raster_prompt(prompt: str) -> str:
        return f"{prompt}\\n{raster_tag}"

    def generate_cached(prompt: str, relative: str) -> str:
        nonlocal router, generated_count
        destination = _public_file(relative)
        # Providers may return PNG, JPEG or WebP regardless of the requested suffix.
        # Check all supported image suffixes so generated assets are actually cached.
        candidates = [destination.with_suffix(ext) for ext in (".png", ".jpg", ".jpeg", ".webp")]
        for cached in candidates:
            if cached.is_file() and cached.stat().st_size > 1024:
                return cached.resolve().relative_to((ROOT / "public").resolve()).as_posix()
        if generated_count >= max_assets:
            raise RuntimeError(
                f"Layered AI asset budget reached ({max_assets}); increase MAX_LAYERED_AI_ASSETS explicitly"
            )
        if router is None:
            router = FreeFirstImageRouter()
        generated_count += 1
        generated = router.generate(prompt, destination)
        return generated.resolve().relative_to((ROOT / "public").resolve()).as_posix()

    def remove_background_cached(media_path: str, relative: str) -> str:
        nonlocal background_remover
        destination = _public_file(relative)
        if destination.is_file() and destination.stat().st_size > 1024:
            return destination.resolve().relative_to((ROOT / "public").resolve()).as_posix()
        if background_remover is None:
            from .providers import CloudflareBackgroundRemover
            background_remover = CloudflareBackgroundRemover()
        source = _public_file(media_path)
        output = background_remover.remove(source, destination)
        return output.resolve().relative_to((ROOT / "public").resolve()).as_posix()

    for scene in item.scenes:
        visual = scene.visual
        if visual.mode == "asset":
            if not visual.asset_ids:
                raise ValueError(f"Scene {scene.scene_id} uses asset mode but has no approved asset ID")
            from .assets import AssetCatalog
            catalog = AssetCatalog(storage / "asset-library.sqlite3")
            try:
                record = catalog.get_approved(visual.asset_ids[0])
            finally:
                catalog.close()
            source = Path(record["path"])
            destination = _public_file(f"assets/{visual.asset_ids[0]}-{source.name}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            if source.resolve() != destination.resolve():
                shutil.copy2(source, destination)
            visual.media_path = f"assets/{visual.asset_ids[0]}-{source.name}"
            continue

        if visual.mode != "ai":
            continue

        plans = (
            plan_scene_layers(
                scene.scene_id,
                visual.brief,
                visual.prompt or visual.brief,
                visual.model_dump(mode="python"),
            )
            if visual.composition == "layered" and not visual.layers
            else []
        )
        environment_plan = next((plan for plan in plans if plan.role == "environment"), None)

        if visual.media_path:
            media = _public_file(visual.media_path)
            if not media.is_file():
                raise FileNotFoundError(f"Scene {scene.scene_id} media not found: {media}")
            # A supplied base plate already owns the environment; do not generate
            # a second, competing environment layer over it.
            plans = [plan for plan in plans if plan.role != "environment"]
        elif environment_plan is not None:
            # In layered mode the environment plate is the base image. The
            # remaining plans are transparent/isolated motion layers, preventing
            # duplicated subjects and mismatched full-scene compositions.
            digest = prompt_digest(raster_prompt(environment_plan.prompt))
            try:
                visual.media_path = generate_cached(
                    raster_prompt(environment_plan.prompt),
                    f"ai/{project_id}-{scene.scene_id}-environment-{digest}.png",
                )
                plans = [plan for plan in plans if plan.role != "environment"]
            except Exception as exc:
                visual.mode = "procedural"
                reason = " ".join(str(exc).split())[:500]
                warnings.append(
                    f"{scene.scene_id}: environment AI visual fallback to procedural: {reason}"
                )
                continue
        else:
            base_prompt = (visual.prompt or visual.brief) + (
                ". Vertical 9:16 cinematic documentary realism, clear focal subject, "
                "safe crop margins, coherent environment, no text or watermark."
            )
            digest = prompt_digest(raster_prompt(base_prompt))
            try:
                visual.media_path = generate_cached(
                    raster_prompt(base_prompt), f"ai/{project_id}-{scene.scene_id}-base-{digest}.png"
                )
            except Exception as exc:
                visual.mode = "procedural"
                reason = " ".join(str(exc).split())[:500]
                warnings.append(f"{scene.scene_id}: base AI visual fallback to procedural: {reason}")
                continue

        if visual.composition != "layered" or visual.layers:
            continue

        for plan in plans:
            digest = prompt_digest(raster_prompt(plan.prompt))
            relative = f"ai/{project_id}-{scene.scene_id}-{plan.role}-{digest}.png"
            try:
                media_path = generate_cached(raster_prompt(plan.prompt), relative)
                blend_mode = plan.blend_mode
                if plan.role == "focal-subject" or plan.role.startswith("support-"):
                    if cutouts_enabled:
                        import hashlib
                        source_bytes = _public_file(media_path).read_bytes()
                        source_digest = hashlib.sha256(source_bytes).hexdigest()[:12]
                        cutout_model = os.getenv("CLOUDFLARE_BACKGROUND_REMOVAL_MODEL", "bria/rmbg-3.0")
                        cutout_digest = prompt_digest(f"{source_digest}:{cutout_model}")
                        cutout_relative = relative.removesuffix(".png") + f"-{cutout_digest}-cutout.png"
                        media_path = remove_background_cached(media_path, cutout_relative)
                        blend_mode = "normal"
                    else:
                        # Until a transparent cutout is enabled, use a black-plate
                        # screen composite instead of covering the base environment.
                        blend_mode = "screen"
                from .models import VisualLayerSpec
                visual.layers.append(VisualLayerSpec.model_validate({
                    "media_path": media_path,
                    "role": plan.role,
                    "x": plan.x, "y": plan.y,
                    "width": plan.width, "height": plan.height,
                    "opacity": plan.opacity, "z_index": plan.z_index,
                    "movement": plan.movement, "blend_mode": blend_mode,
                }))
            except Exception as exc:
                reason = " ".join(str(exc).split())[:350]
                if cutouts_enabled and (
                    plan.role == "focal-subject" or plan.role.startswith("support-")
                ):
                    # When transparent cutouts are explicitly enabled, silently
                    # dropping a subject layer would produce a misleadingly
                    # successful but visually incomplete production render.
                    raise RuntimeError(
                        f"{scene.scene_id}/{plan.role}: required background removal failed: {reason}"
                    ) from exc
                warnings.append(f"{scene.scene_id}/{plan.role}: layer skipped: {reason}")
    return warnings


@app.command()
def synthesize(project: Path = typer.Argument(..., exists=True, readable=True),
               output: Path = typer.Option(Path("public/audio/narration.wav"))):
    """Generate Gemini narration and write its public/relative path into the project JSON."""
    item = load_project(project)
    script = " ".join(scene.narration.strip() for scene in item.scenes if scene.narration.strip())
    if not script:
        raise typer.BadParameter("No narration text found in project scenes")
    destination = output if output.is_absolute() else (ROOT / output)
    from .gemini_tts import GeminiTTSProvider
    GeminiTTSProvider().synthesize(script, item.audio.voice, destination)
    public_root = (ROOT / "public").resolve()
    try:
        relative = destination.resolve().relative_to(public_root).as_posix()
    except ValueError as exc:
        raise typer.BadParameter("Narration output must be inside the Remotion public/ directory") from exc
    data = json.loads(project.read_text(encoding="utf-8"))
    data.setdefault("audio", {})["narration_path"] = relative
    write_json(project, data)
    print(f"[green]Narration created and linked:[/green] {destination} ({relative})")


@app.command()
def render(project: Path = typer.Argument(..., exists=True, readable=True),
           storage: Path = typer.Option(Path("storage")),
           test_tone_audio: bool = typer.Option(False, "--test-tone-audio", help="CI-only synthetic audio; never use for production.")):
    """Run the dependency-aware production pipeline and reject missing or silent narration."""
    import hashlib
    from .pipeline import PipelineRunner, StageTask
    item = load_project(project)
    if not (ROOT / "package.json").is_file():
        raise RuntimeError(
            f"Remotion project not found at {ROOT}. Run from the repository root or set VIDEO_ENGINE_ROOT."
        )
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and ffprobe are required for render and QC")

    base = ensure_project_dirs(storage, item.project_id)
    job_id = f"{item.project_id}-render"
    state = StateStore(storage / "engine-state.sqlite3")
    runner = PipelineRunner(state, job_id)
    source_checksum = sha256_file(project)
    warnings: list[str] = []
    visual_manifest = base / "storyboards" / "visual-manifest.json"
    narration_path_holder: dict[str, Path] = {}
    props_path = base / "storyboards" / "render-props.json"
    output = base / "renders" / f"{item.project_id}.mp4"
    report_path = base / "reports" / "qc.json"

    def checksum(*parts: str) -> str:
        digest = hashlib.sha256()
        for part in parts:
            digest.update(part.encode("utf-8"))
            digest.update(b"\0")
        return digest.hexdigest()

    def uri(path: Path) -> str:
        return "file://" + str(path.resolve())

    asset_signatures: dict[str, str] = {}
    asset_scenes = [scene for scene in item.scenes if scene.visual.mode == "asset"]
    if asset_scenes:
        from .assets import AssetCatalog
        catalog = AssetCatalog(storage / "asset-library.sqlite3")
        try:
            for scene in asset_scenes:
                if not scene.visual.asset_ids:
                    raise ValueError(f"Scene {scene.scene_id} uses asset mode but has no approved asset ID")
                asset_id = scene.visual.asset_ids[0]
                record = catalog.get_approved(asset_id)
                asset_signatures[asset_id] = record["checksum_sha256"]
        finally:
            catalog.close()

    # Include every referenced local media file in cache keys. A path can stay
    # unchanged while its bytes are replaced; path-only caching would then reuse
    # stale visuals, music, or sound effects.
    media_signatures: dict[str, str] = {}
    referenced_media = set()
    for scene in item.scenes:
        if scene.visual.media_path:
            referenced_media.add(scene.visual.media_path)
        for layer in scene.visual.layers:
            referenced_media.add(layer.media_path)
        for cue in scene.audio_cues:
            referenced_media.add(cue.media_path)
    if item.audio.music_path:
        referenced_media.add(item.audio.music_path)
    for relative in sorted(referenced_media):
        media_path = _public_file(relative)
        if media_path.is_file():
            media_signatures[relative] = sha256_file(media_path)
        else:
            media_signatures[relative] = "missing"

    visual_input = checksum(
        source_checksum,
        os.getenv("CLOUDFLARE_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell"),
        os.getenv("AI_HORDE_MAX_WAIT_SECONDS", "240"),
        os.getenv("IMAGE_PROVIDER_ORDER", "cloudflare,horde"),
        os.getenv("CLOUDFLARE_IMAGE_STEPS", "4"),
        os.getenv("IMAGE_GENERATION_WIDTH", "640"),
        os.getenv("IMAGE_GENERATION_HEIGHT", "1152"),
        os.getenv("MAX_LAYERED_AI_ASSETS", "42"),
        os.getenv("CLOUDFLARE_ENABLE_BACKGROUND_REMOVAL", "false"),
        os.getenv("CLOUDFLARE_BACKGROUND_REMOVAL_MODEL", "bria/rmbg-3.0"),
        json.dumps(asset_signatures, sort_keys=True),
        json.dumps(media_signatures, sort_keys=True),
    )
    previous_visual_stage = state.get_stage(job_id, "visuals") or {}
    if previous_visual_stage.get("status") == "COMPLETED" and visual_manifest.is_file():
        cached_manifest = json.loads(visual_manifest.read_text(encoding="utf-8"))
        missing_media = [
            scene_id for scene_id, visual in cached_manifest.items()
            if (
                (visual.get("media_path") and not _public_file(visual["media_path"]).is_file())
                or any(
                    not _public_file(layer["media_path"]).is_file()
                    for layer in visual.get("layers", [])
                )
            )
        ]
        if missing_media:
            state.set_stage(job_id, "visuals", "FAILED", visual_input,
                            error="Cached media missing: " + ", ".join(missing_media))
    audio_input = checksum(
        source_checksum,
        "test-tone" if test_tone_audio else os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"),
        os.getenv("GEMINI_TTS_MODELS", "gemini-3.8-flash-tts,gemini-3.8-flash-lite-tts,gemini-3.1-flash-tts-preview,gemini-2.5-flash-tts"),
        os.getenv("GEMINI_TTS_MAX_REQUESTS_PER_MODEL", "3"),
        os.getenv("GEMINI_TTS_CHUNK_WORDS", "18"),
        (os.getenv("GEMINI_TTS_STYLE") or "Natural Indonesian documentary narration; clear diction; warm, confident, moderate pace."),
        item.audio.voice, "audio-chunk-sync-v6-multi-model-cache",
    )
    if item.audio.narration_path:
        existing_audio = _public_file(item.audio.narration_path)
        if existing_audio.is_file():
            audio_input = checksum(audio_input, sha256_file(existing_audio))
    timeline_input = checksum(source_checksum, visual_input, audio_input, "timeline-v3-audio-duration")
    renderer_sources = sorted((ROOT / "src" / "remotion").glob("**/*"))
    renderer_signatures = {
        path.relative_to(ROOT).as_posix(): sha256_file(path)
        for path in renderer_sources if path.is_file()
    }
    render_input = checksum(
        timeline_input,
        sha256_file(ROOT / "package.json"),
        json.dumps(renderer_signatures, sort_keys=True),
        "renderer-v4-audio-duration",
    )
    # File metadata makes QC rerun when a cached MP4 is externally replaced or
    # modified, even if its render inputs have not changed.
    output_fingerprint = (
        f"{output.stat().st_size}:{output.stat().st_mtime_ns}" if output.is_file() else "missing"
    )
    qc_input = checksum(render_input, output_fingerprint, "audio-qc-v4-subtitle")

    def make_visuals() -> str:
        warnings.extend(_prepare_visuals(item, item.project_id, storage))
        manifest = {
            scene.scene_id: {
                "mode": scene.visual.mode,
                "media_path": scene.visual.media_path,
                "layers": [layer.model_dump(mode="json") for layer in scene.visual.layers],
            }
            for scene in item.scenes
        }
        write_json(visual_manifest, manifest)
        return uri(visual_manifest)

    def make_audio() -> str:
        if test_tone_audio:
            tone_path = _public_file(f"audio/{item.project_id}-ci-tone.wav")
            tone_path.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi", "-i",
                "sine=frequency=440:duration=" + str(item.timeline_frames / item.output.fps),
                "-ar", "24000", "-ac", "1", str(tone_path),
            ], check=True, capture_output=True)
            narration_path_holder["path"] = tone_path
            return uri(tone_path)

        if item.audio.narration_path:
            audio_path = _public_file(item.audio.narration_path)
            if not audio_path.is_file():
                raise FileNotFoundError(f"Narration audio file not found: {audio_path}")
        else:
            narration = " ".join(scene.narration.strip() for scene in item.scenes if scene.narration.strip())
            if not narration:
                raise RuntimeError("Project has no narration text; refusing to render a silent production video")
            from .gemini_tts import GeminiTTSRouter
            import hashlib
            import wave

            max_per_model = max(1, int(os.getenv("GEMINI_TTS_MAX_REQUESTS_PER_MODEL", "3")))
            chunk_words = max(7, int(os.getenv("GEMINI_TTS_CHUNK_WORDS", "18")))
            router = GeminiTTSRouter(max_requests_per_model=max_per_model)
            audio_path = _public_file(f"audio/{item.project_id}-narration.wav")
            audio_path.parent.mkdir(parents=True, exist_ok=True)
            temp_dir = audio_path.parent / f"{item.project_id}-narration-chunks"
            temp_dir.mkdir(parents=True, exist_ok=True)
            combined_frames = bytearray()
            sample_rate = 24000
            total_samples = 0
            style = os.getenv("GEMINI_TTS_STYLE", "").strip() or (
                "Natural Indonesian documentary narration; clear diction; warm, confident, moderate pace."
            )

            def read_cached_chunk(path: Path):
                if not path.is_file() or path.stat().st_size <= 44:
                    return None
                try:
                    with wave.open(str(path), "rb") as cached:
                        params = cached.getparams()
                        if (params.nchannels != 1 or params.sampwidth != 2
                                or params.framerate != sample_rate or params.nframes <= 0):
                            return None
                        frames = cached.readframes(params.nframes)
                        if not frames or not any(frames):
                            return None
                        return frames, len(frames) // params.sampwidth
                except (wave.Error, EOFError):
                    return None

            for scene_index, scene in enumerate(item.scenes):
                scene.narration_cues = []
                words = scene.narration.strip().split()
                chunks = [" ".join(words[index:index + chunk_words])
                          for index in range(0, len(words), chunk_words)]
                scene_start_samples = total_samples
                for chunk_index, chunk in enumerate(chunks):
                    cache_key = hashlib.sha256(
                        f"{scene.scene_id}\\0{chunk}\\0{item.audio.voice}\\0{style}".encode("utf-8")
                    ).hexdigest()[:16]
                    chunk_path = temp_dir / f"scene-{scene_index:02d}-chunk-{chunk_index:03d}-{cache_key}.wav"
                    cached_audio = read_cached_chunk(chunk_path)
                    if cached_audio is None:
                        router.synthesize(chunk, item.audio.voice, chunk_path)
                        cached_audio = read_cached_chunk(chunk_path)
                    if cached_audio is None:
                        raise RuntimeError(f"Cached/generated narration chunk is invalid: {chunk_path.name}")
                    frames, chunk_samples = cached_audio
                    start_frame = round((total_samples - scene_start_samples) * item.output.fps / sample_rate)
                    total_samples += chunk_samples
                    end_frame = round((total_samples - scene_start_samples) * item.output.fps / sample_rate)
                    scene.narration_cues.append(NarrationCue(
                        start_frame=start_frame,
                        end_frame=max(start_frame + 1, end_frame),
                        text=chunk,
                    ))
                    combined_frames.extend(frames)
                scene_audio_frames = round((total_samples - scene_start_samples) * item.output.fps / sample_rate)
                overlap = 24 if scene_index < len(item.scenes) - 1 and scene.transition_out == "fade" else 0
                scene.duration_frames = max(1, scene_audio_frames + overlap)
            with wave.open(str(audio_path), "wb") as output_wav:
                output_wav.setnchannels(1)
                output_wav.setsampwidth(2)
                output_wav.setframerate(sample_rate)
                output_wav.writeframes(bytes(combined_frames))
            narration_path_holder["chunk_aligned"] = True
        # Preserve the approved narration at its natural speed. The timeline
        # is resized from the measured audio duration in make_timeline().
        narration_path_holder["path"] = audio_path
        return uri(audio_path)

    def make_timeline() -> str:
        visual_state = state.get_stage(job_id, "visuals") or {}
        manifest_uri = visual_state.get("output_uri", "")
        manifest_path = Path(manifest_uri[7:]) if manifest_uri.startswith("file://") else visual_manifest
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for scene in item.scenes:
            resolved = manifest.get(scene.scene_id, {})
            scene.visual.mode = resolved.get("mode", scene.visual.mode)
            scene.visual.media_path = resolved.get("media_path")
            from .models import VisualLayerSpec
            scene.visual.layers = [
                VisualLayerSpec.model_validate(layer) for layer in resolved.get("layers", [])
            ]

        audio_state = state.get_stage(job_id, "audio") or {}
        audio_uri = audio_state.get("output_uri", "")
        audio_path = Path(audio_uri[7:]) if audio_uri.startswith("file://") else narration_path_holder.get("path")
        if audio_path is None or not audio_path.is_file():
            raise RuntimeError("Narration stage did not produce a readable audio file")
        try:
            item.audio.narration_path = audio_path.resolve().relative_to((ROOT / "public").resolve()).as_posix()
        except ValueError as exc:
            raise RuntimeError("Narration audio must be inside the Remotion public/ directory") from exc

        duration_probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
            check=True, capture_output=True, text=True,
        )
        audio_seconds = float(duration_probe.stdout.strip())
        if not narration_path_holder.get("chunk_aligned"):
            item.fit_timeline_to_audio(audio_seconds)
        if not item.audio.music_path:
            from .ambient_score import write_ambient_score
            music_path = _public_file(f"audio/{item.project_id}-ambient-score.wav")
            write_ambient_score(music_path, item.timeline_frames / item.output.fps)
            item.audio.music_path = music_path.resolve().relative_to((ROOT / "public").resolve()).as_posix()

        if item.audio.music_path:
            music_path = _public_file(item.audio.music_path)
            if not music_path.is_file():
                raise FileNotFoundError(f"Music audio file not found: {music_path}")
        for scene in item.scenes:
            for cue in scene.audio_cues:
                cue_path = _public_file(cue.media_path)
                if not cue_path.is_file():
                    raise FileNotFoundError(f"Audio cue not found for {scene.scene_id}: {cue_path}")
                if cue.start_frame >= scene.duration_frames:
                    raise ValueError(f"Audio cue starts outside scene {scene.scene_id}")

        write_json(props_path, item.model_dump(mode="json"))
        from .subtitles import create_scene_subtitles
        create_scene_subtitles(item, base / "subtitles" / f"{item.project_id}.srt")
        return uri(props_path)

    def render_video() -> str:
        command = ["npm", "run", "render", "--", str(output), "--props", str(props_path),
                   "--codec", "h264", "--fps", str(item.output.fps),
                   "--width", str(item.output.width), "--height", str(item.output.height)]
        subprocess.run(command, cwd=ROOT, check=True)
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError("Remotion completed without a non-empty MP4")
        return uri(output)

    def quality_control() -> str:
        if not output.is_file():
            raise FileNotFoundError(output)
        # Re-encode the real mix to normalized AAC; never synthesize a silent fallback track.
        normalized = output.with_name(output.stem + ".normalized.mp4")
        subprocess.run([
            "ffmpeg", "-y", "-i", str(output), "-map", "0:v:0", "-map", "0:a:0",
            "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac",
            "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(normalized),
        ], check=True, capture_output=True)
        normalized.replace(output)
        expected = item.timeline_frames / item.output.fps
        report = run_qc(output, item.output.width, item.output.height, item.output.fps,
                        expected, audio_required=True)
        report["warnings"] = warnings
        report["narration_source"] = "synthetic_ci_tone" if test_tone_audio else "gemini_or_project_audio"
        subtitle_path = base / "subtitles" / f"{item.project_id}.srt"
        report["subtitle_file"] = str(subtitle_path)
        report["checks"]["subtitle_file"] = subtitle_path.is_file() and subtitle_path.stat().st_size > 0
        report["passed"] = all(report["checks"].values())
        write_json(report_path, report)
        if not report["passed"]:
            raise RuntimeError(f"QC failed: {report['checks']}")
        return uri(report_path)

    tasks = [
        StageTask("visuals", visual_input, make_visuals),
        StageTask("audio", audio_input, make_audio, dependencies=("visuals",)),
        StageTask("timeline", timeline_input, make_timeline, dependencies=("visuals", "audio")),
        StageTask("render", render_input, render_video, dependencies=("timeline",)),
        StageTask("qc", qc_input, quality_control, dependencies=("render",)),
    ]
    try:
        runner.run(tasks)
        print(f"[green]Render + audio QC passed:[/green] {output}")
        print(f"QC report: {report_path}")
        for warning in warnings:
            print(f"[yellow]Warning:[/yellow] {warning}")
    finally:
        state.close()

@app.command()
def qc(video: Path = typer.Argument(..., exists=True, readable=True),
       width: int = typer.Option(1080), height: int = typer.Option(1920),
       fps: int = typer.Option(30), duration: float = typer.Option(45.0),
       report: Path = typer.Option(Path("qc-report.json"))):
    """Run technical checks on an existing video."""
    result = run_qc(video, width, height, fps, duration)
    write_json(report, result)
    print(json.dumps(result, indent=2))
    if not result["passed"]:
        raise typer.Exit(code=1)

@app.command()
def catalog_register(asset_id: str, path: Path, kind: str, license_name: str,
                     source_url: str = "", creator: str = "", notes: str = "",
                     database: Path = typer.Option(Path("storage/asset-library.sqlite3"))):
    """Register an asset; all new assets require an explicit review."""
    from .assets import AssetCatalog
    catalog = AssetCatalog(database)
    try:
        catalog.register(asset_id, path, kind, license_name, source_url or None, creator or None, notes)
        print(f"[green]Registered[/green] {asset_id}; review status is NEEDS_REVIEW.")
    finally:
        catalog.close()

@app.command()
def catalog_approve(asset_id: str, reviewer_note: str = "",
                    database: Path = typer.Option(Path("storage/asset-library.sqlite3"))):
    """Approve a registered asset after its license and permitted use are verified."""
    from .assets import AssetCatalog
    catalog = AssetCatalog(database)
    try:
        catalog.approve(asset_id, reviewer_note)
        print(f"[green]Approved[/green] {asset_id}")
    finally:
        catalog.close()

if __name__ == "__main__":
    app()