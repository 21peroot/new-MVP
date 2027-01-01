from __future__ import annotations
import json
import os
import shutil
import subprocess
from pathlib import Path
import typer
from rich import print
from .models import Project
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
    from .providers import OpenAICompatibleProvider
    batch = OpenAICompatibleProvider().generate_ideas(pillar, count)
    write_json(output, batch.model_dump(mode="json"))
    print(f"[green]Idea batch created:[/green] {output}")
    print("Choose a topic manually before beginning research.")

@app.command()
def research(topic: str, output: Path = typer.Option(Path("storage/research/research.json"))):
    """Generate a sourced research draft; every claim remains unverified pending human review."""
    from .providers import OpenAICompatibleProvider
    packet = OpenAICompatibleProvider().research(topic)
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
    from .providers import OpenAICompatibleProvider
    from .research import ResearchPacket
    packet = ResearchPacket.model_validate_json(research_file.read_text(encoding="utf-8"))
    draft = OpenAICompatibleProvider().generate_script(packet, duration)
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
def generate_video(prompt: str, output: Path = typer.Option(Path("storage/video/scene.mp4")),
                   provider: str = typer.Option("kling", help="kling or runway"),
                   image_url: str = typer.Option("", help="Public image URL required by Runway"),
                   duration: int = typer.Option(5, min=5, max=15)):
    """Generate a paid cinematic scene; explicit provider and spend opt-in are required."""
    if provider == "kling":
        from .providers import KlingVideoProvider
        path = KlingVideoProvider().generate(prompt, output, duration)
    elif provider == "runway":
        if not image_url:
            raise typer.BadParameter("--image-url is required for Runway image-to-video")
        from .providers import RunwayVideoProvider
        path = RunwayVideoProvider().generate(image_url, prompt, output, duration)
    else:
        raise typer.BadParameter("Provider must be kling or runway")
    print(f"[green]Video generated:[/green] {path}")


@app.command()
def generate_presenter(script: str, output: Path = typer.Option(Path("storage/video/presenter.mp4")),
                       avatar_id: str = typer.Option(""), voice_id: str = typer.Option("")):
    """Generate a HeyGen avatar presenter video; requires explicit paid-generation opt-in."""
    from .providers import HeyGenAvatarProvider
    path = HeyGenAvatarProvider().generate(script, output, avatar_id or None, voice_id or None)
    print(f"[green]Presenter video generated:[/green] {path}")

@app.command()
def validate(project: Path = typer.Argument(..., exists=True, readable=True)):
    """Validate project schema, script approval, and scene timing."""
    item = load_project(project)
    print(f"[green]Valid[/green] {item.project_id}: {len(item.scenes)} scenes, {item.total_frames} frames ({item.total_frames/item.output.fps:.2f}s)")

@app.command()
def prepare(project: Path = typer.Argument(..., exists=True, readable=True),
            storage: Path = typer.Option(Path("storage"))):
    """Compile storyboard and scene-level subtitle draft."""
    print(json.dumps(prepare_project(load_project(project), storage), indent=2))

@app.command()
def synthesize(project: Path = typer.Argument(..., exists=True, readable=True),
               output: Path = typer.Option(Path("public/audio/narration.wav"))):
    """Generate Indonesian narration using Gemini TTS (Google AI Studio API)."""
    item = load_project(project)
    script = " ".join(scene.narration.strip() for scene in item.scenes if scene.narration.strip())
    if not script:
        raise typer.BadParameter("No narration text found in project scenes")
    from .gemini_tts import GeminiTTSProvider
    GeminiTTSProvider().synthesize(script, item.audio.voice, output)
    print(f"[green]Narration created:[/green] {output}")
    print("Set audio.narration_path to the path relative to public/ before rendering.")

@app.command()
def render(project: Path = typer.Argument(..., exists=True, readable=True),
           storage: Path = typer.Option(Path("storage"))):
    """Render through Remotion, ensure an AAC track, and run technical QC."""
    item = load_project(project)
    if not (ROOT / "package.json").is_file():
        raise RuntimeError(
            f"Remotion project not found at {ROOT}. Run from the repository root or set VIDEO_ENGINE_ROOT."
        )
    base = ensure_project_dirs(storage, item.project_id)
    job_id = f"{item.project_id}-render"
    state = StateStore(storage / "engine-state.sqlite3")
    checksum = sha256_file(project)
    state.set_stage(job_id, "render", "RUNNING", checksum)
    try:
        props_path = base / "storyboards" / "render-props.json"
        write_json(props_path, item.model_dump(mode="json"))
        output = base / "renders" / f"{item.project_id}.mp4"
        if not shutil.which("npm"):
            raise RuntimeError("npm not found")
        command = ["npm", "run", "render", "--", str(output), "--props", str(props_path),
                   "--codec", "h264", "--fps", str(item.output.fps),
                   "--width", str(item.output.width), "--height", str(item.output.height)]
        subprocess.run(command, cwd=ROOT, check=True)
        ffprobe, ffmpeg = shutil.which("ffprobe"), shutil.which("ffmpeg")
        if not ffprobe or not ffmpeg:
            raise RuntimeError("FFmpeg and ffprobe are required for finalization and QC")
        metadata = json.loads(subprocess.run(
            [ffprobe, "-v", "error", "-show_streams", "-of", "json", str(output)],
            check=True, capture_output=True, text=True).stdout)
        has_audio = any(s.get("codec_type") == "audio" for s in metadata.get("streams", []))
        if not has_audio:
            silent = output.with_name(output.stem + ".with-audio.mp4")
            subprocess.run([ffmpeg, "-y", "-i", str(output), "-f", "lavfi", "-i",
                "anullsrc=channel_layout=stereo:sample_rate=48000", "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-shortest", str(silent)], check=True)
            silent.replace(output)
        expected = item.total_frames / item.output.fps
        report = run_qc(output, item.output.width, item.output.height, item.output.fps, expected)
        report_path = base / "reports" / "qc.json"
        write_json(report_path, report)
        if not report["passed"]:
            raise RuntimeError(f"QC failed; see {report_path}")
        state.set_stage(job_id, "render", "COMPLETED", checksum, str(output))
        print(f"[green]Render + QC passed:[/green] {output}")
    except Exception as exc:
        state.set_stage(job_id, "render", "FAILED", checksum, error=str(exc))
        raise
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
