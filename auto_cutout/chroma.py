"""Chroma-key: replace a target color (with tolerance) with alpha=0."""

from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np


def chroma_to_alpha(
    input_path: str | Path,
    output_path: str | Path,
    target: tuple[int, int, int] = (255, 255, 255),
    tolerance: int = 50,
    edge_feather: float = 0.0,
) -> None:
    """Replace pixels near `target` color with alpha=0.

    Args:
        input_path: source image (any mode).
        output_path: destination (will be RGBA PNG).
        target: RGB color to remove. Common: (255,255,255) white,
                (0,255,0) green, (255,0,255) magenta, (0,0,0) black.
        tolerance: max RGB-cube distance to count as "background"
                   (0-441). Typical 30-70. Higher = more aggressive.
        edge_feather: gaussian blur radius on alpha mask (px). 0 = hard.
    """
    im = Image.open(input_path).convert("RGBA")
    arr = np.array(im)
    rgb = arr[..., :3].astype(np.int32)
    target_arr = np.array(target, dtype=np.int32)
    dist = np.sqrt(np.sum((rgb - target_arr) ** 2, axis=-1))
    mask = dist < tolerance
    alpha = arr[..., 3].copy()
    alpha[mask] = 0
    arr[..., 3] = alpha

    if edge_feather > 0:
        alpha_im = Image.fromarray(alpha)
        alpha_blur = alpha_im.filter(ImageFilter.GaussianBlur(edge_feather))
        arr[..., 3] = np.array(alpha_blur)

    out_im = Image.fromarray(arr, "RGBA")
    out_im.save(output_path, optimize=True)
