"""AI-based cutout via rembg (U²-Net) — fallback for complex subjects."""

from __future__ import annotations
from pathlib import Path

try:
    from rembg import remove, new_session
    _HAS_REMBG = True
except ImportError:
    _HAS_REMBG = False

_session = None


def ai_cutout(input_path: str | Path, output_path: str | Path, model_name: str | None = None) -> None:
    """Remove background using rembg (U²-Net AI segmentation).

    Best for: people, animals, complex subjects with detailed silhouettes.
    Not ideal for: hollow shapes, anything overlapping the bg color.
    """
    if not _HAS_REMBG:
        raise ImportError(
            "rembg not installed. Run: pip install 'auto-cutout[ai]'"
        )
    global _session
    if _session is None:
        _session = new_session(model_name) if model_name else new_session()
    data = Path(input_path).read_bytes()
    out = remove(data, session=_session)
    Path(output_path).write_bytes(out)
