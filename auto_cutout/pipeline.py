"""High-level pipeline: chroma + despill in one call, with smart_cutout dispatcher."""

from __future__ import annotations
from pathlib import Path
import shutil
from typing import Union

from .chroma import chroma_to_alpha
from .despill import despill_image


_NAMED_COLORS = {
    "white":   (255, 255, 255),
    "green":   (0, 255, 0),
    "magenta": (255, 0, 255),
    "black":   (0, 0, 0),
    "blue":    (0, 0, 255),
    "red":     (255, 0, 0),
}


def _resolve_color(bg: Union[str, tuple]) -> tuple[int, int, int]:
    """Accept named colors, hex strings, or RGB tuples."""
    if isinstance(bg, tuple):
        return tuple(bg)
    if isinstance(bg, str):
        if bg.startswith("#"):
            h = bg.lstrip("#")
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        if bg in _NAMED_COLORS:
            return _NAMED_COLORS[bg]
    raise ValueError(f"Unknown color: {bg!r}. Use 'white'/'green'/'#FFFFFF'/(255,255,255).")


def cutout(
    input_path: str | Path,
    output_path: str | Path,
    bg: Union[str, tuple] = "white",
    chroma_tolerance: int = 50,
    erode_px: int = 2,
    feather_radius: float = 0.6,
) -> Path:
    """One-call chroma-key + despill pipeline.

    Args:
        input_path: raw image with solid bg color.
        output_path: clean RGBA PNG output.
        bg: background color to remove. Named ('white'/'green'/'magenta'/'black'),
            hex ('#FFFFFF'), or RGB tuple ((255,255,255)).
        chroma_tolerance: 0-441, how close to bg counts as "background".
        erode_px: shrink mask by N px to remove edge contamination.
        feather_radius: gaussian on final alpha, 0 = hard pixel-art edges.

    Returns:
        Path to the output file.
    """
    color = _resolve_color(bg)
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    chroma_to_alpha(str(input_path), str(output_path), target=color,
                    tolerance=chroma_tolerance, edge_feather=0)
    despill_image(str(output_path), str(output_path), bg_color=color,
                  erode_px=erode_px, feather_radius=feather_radius)
    return output_path


def smart_cutout(
    input_path: str | Path,
    output_path: str | Path,
    prefer: str = "chroma",
    bg: Union[str, tuple] = "white",
    chroma_tolerance: int = 50,
    erode_px: int = 2,
    feather_radius: float = 0.6,
) -> Path:
    """Dispatch to chroma+despill OR AI rembg based on `prefer`.

    Args:
        prefer: "chroma" (default) or "ai".
    """
    if prefer == "ai":
        from .ai_cutout import ai_cutout
        ai_cutout(input_path, output_path)
        return Path(output_path)
    return cutout(input_path, output_path, bg=bg,
                  chroma_tolerance=chroma_tolerance,
                  erode_px=erode_px,
                  feather_radius=feather_radius)
