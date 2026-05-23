"""Smoke tests for chroma + despill pipeline."""
from pathlib import Path
import numpy as np
from PIL import Image

from auto_cutout import cutout, chroma_to_alpha, despill_image


def _make_test_image(path: Path, bg_color=(255, 255, 255)):
    """Create a simple test image: red square on bg."""
    arr = np.full((100, 100, 3), bg_color, dtype=np.uint8)
    arr[25:75, 25:75] = [200, 30, 30]  # red square
    Image.fromarray(arr).save(path)


def test_chroma_removes_white_bg(tmp_path: Path):
    src = tmp_path / "src.png"
    dst = tmp_path / "dst.png"
    _make_test_image(src, (255, 255, 255))
    chroma_to_alpha(str(src), str(dst), target=(255, 255, 255), tolerance=30)
    arr = np.array(Image.open(dst).convert("RGBA"))
    assert arr[0, 0, 3] == 0, "corner pixel (was white) should be transparent"
    assert arr[50, 50, 3] == 255, "center pixel (red square) should be opaque"


def test_cutout_pipeline_end_to_end(tmp_path: Path):
    src = tmp_path / "src.png"
    dst = tmp_path / "dst.png"
    _make_test_image(src, (255, 255, 255))
    out = cutout(src, dst, bg="white")
    assert out.exists()
    arr = np.array(Image.open(out).convert("RGBA"))
    # corner should be transparent
    assert arr[0, 0, 3] == 0
    # center should still be opaque (red preserved)
    assert arr[50, 50, 3] > 200
    assert arr[50, 50, 0] > 150  # still red
