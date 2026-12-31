from pathlib import Path
import pytest
from engine.assets import AssetCatalog

def test_unverified_asset_is_blocked(tmp_path: Path):
    media = tmp_path / "sample.txt"
    media.write_text("test", encoding="utf-8")
    catalog = AssetCatalog(tmp_path / "assets.sqlite3")
    catalog.register("a1", media, "text", "UNVERIFIED")
    with pytest.raises(PermissionError):
        catalog.get_approved("a1")
    catalog.close()
