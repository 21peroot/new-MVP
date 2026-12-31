from __future__ import annotations
import json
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

app = typer.Typer(help="Cloud video production engine")
ROOT = Path(__file__).resolve().parents[1]

def load_project(path: Path) -> Project:
    return Project.model_validate_json(path.read_text(encoding="utf-8"))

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
               output: Path = typer.Option(Path("public/audio/narration.mp3"))):
    """Generate Indonesian narration using the optional Edge TTS adapter."""
    item = load_project(project)
    script = " ".join(scene.narration.strip() for scene in item.scenes if scene.narration.strip())
    if not script:
        raise typer.BadParameter("No narration text found in project scenes")
    from .providers import EdgeTTSProvider
    EdgeTTSProvider().synthesize(script, item.audio.voice, output)
    print(f"[green]Narration created:[/green] {output}")
    print("Set audio.narration_path to the path relative to public/ before rendering.")

@app.command()
def render(project: Path = typer.Argument(..., exists=True, readable=True),
           storage: Path = typer.Option(Path("storage"))):
    """Render through Remotion, ensure an AAC track, and run technical QC."""
    item = load_project(project)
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
