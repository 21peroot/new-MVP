import subprocess
import sys
from pathlib import Path


def test_openvoice_indonesian_poc_help_does_not_require_model_dependencies():
    script = Path(__file__).parents[1] / "tools" / "openvoice_indonesian_poc.py"
    result = subprocess.run(
        [sys.executable, str(script), "--help"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--source" in result.stdout
    assert "--reference" in result.stdout
    assert "--converter-dir" in result.stdout
