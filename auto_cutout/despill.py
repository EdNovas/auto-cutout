"""Edge despill + alpha erosion: removes chroma-key halo / fringe."""

from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np


def alpha_erode(alpha: np.ndarray, px: int) -> np.ndarray:
    """Shrink the opaque region by `px` pixels (binary erosion via MinFilter)."""
    if px <= 0:
        return alpha
    a_im = Image.fromarray(alpha)
    for _ in range(px):
        a_im = a_im.filter(ImageFilter.MinFilter(3))
    return np.array(a_im)


def despill(rgb: np.ndarray, alpha: np.ndarray, bg: tuple[int, int, int]) -> np.ndarray:
    """Un-premultiply edge pixels: recover pure subject color, removing bg tint.

    Math:
        observed = subject * alpha + bg * (1 - alpha)
        subject  = (observed - bg * (1 - alpha)) / alpha
    Only applied to anti-aliased edge pixels (0.05 < alpha < 0.99).
    """
    rgb_f = rgb.astype(np.float32)
    a_f = (alpha.astype(np.float32) / 255.0)[..., None]
    bg_arr = np.array(bg, dtype=np.float32)
    edge_mask = (a_f > 0.05) & (a_f < 0.99)
    safe_alpha = np.where(a_f > 0.05, a_f, 1.0)
    recovered = (rgb_f - bg_arr * (1.0 - safe_alpha)) / safe_alpha
    recovered = np.clip(recovered, 0, 255)
    out = np.where(edge_mask, recovered, rgb_f)
    return np.clip(out, 0, 255).astype(np.uint8)


def feather_alpha(alpha: np.ndarray, radius: float) -> np.ndarray:
    """Soft-blur the alpha mask for natural blend."""
    if radius <= 0:
        return alpha
    a_im = Image.fromarray(alpha)
    a_im = a_im.filter(ImageFilter.GaussianBlur(radius))
    return np.array(a_im)


def despill_image(
    input_path: str | Path,
    output_path: str | Path,
    bg_color: tuple[int, int, int] = (255, 255, 255),
    erode_px: int = 2,
    feather_radius: float = 0.6,
) -> None:
    """Full despill pipeline: erode → un-premultiply edges → feather.

    Args:
        input_path: source RGBA image (post chroma-key).
        output_path: destination.
        bg_color: the chroma-key color used (for un-premultiply math).
        erode_px: shrink mask by N px (removes outermost polluted ring).
        feather_radius: gaussian on final alpha (0 = hard edges, 0.6 ≈ smooth).
    """
    im = Image.open(input_path).convert("RGBA")
    arr = np.array(im)
    rgb = arr[..., :3]
    alpha = arr[..., 3]

    alpha = alpha_erode(alpha, erode_px)
    rgb_clean = despill(rgb, alpha, bg_color)
    alpha = feather_alpha(alpha, feather_radius)

    result = np.dstack([rgb_clean, alpha])
    Image.fromarray(result, "RGBA").save(output_path, optimize=True)
