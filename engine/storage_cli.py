from pathlib import Path
import typer
from rich import print

app = typer.Typer(help="Object storage commands")

@app.command()
def upload(source: Path = typer.Argument(..., exists=True, readable=True),
          key: str = typer.Argument(...)):
    """Upload a local file to the configured S3-compatible bucket."""
    from .storage_backends import S3CompatibleStorageBackend
    backend = S3CompatibleStorageBackend()
    uri = backend.put(source, key)
    print(f"[green]Uploaded:[/green] {uri}")

@app.command()
def download(key: str = typer.Argument(...),
             destination: Path = typer.Argument(...)):
    """Download an object from the configured S3-compatible bucket."""
    from .storage_backends import S3CompatibleStorageBackend
    backend = S3CompatibleStorageBackend()
    path = backend.get(key, destination)
    print(f"[green]Downloaded:[/green] {path}")

@app.command()
def delete(key: str = typer.Argument(...)):
    """Delete an object from the configured S3-compatible bucket."""
    from .storage_backends import S3CompatibleStorageBackend
    backend = S3CompatibleStorageBackend()
    backend.delete(key)
    print(f"[green]Deleted:[/green] {key}")
