"""auto-cutout: automated background removal with edge halo cleanup."""

from .chroma import chroma_to_alpha
from .despill import despill_image, alpha_erode
from .pipeline import cutout, smart_cutout

try:
    from .ai_cutout import ai_cutout
except ImportError:
    def ai_cutout(*args, **kwargs):
        raise ImportError(
            "AI cutout requires `rembg`. Install with: pip install 'auto-cutout[ai]'"
        )

__all__ = [
    "chroma_to_alpha",
    "despill_image",
    "alpha_erode",
    "cutout",
    "smart_cutout",
    "ai_cutout",
]

__version__ = "0.1.0"
