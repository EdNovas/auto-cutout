# auto-cutout

> Automated background removal for AI-generated images, with edge halo cleanup.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

## What it does

AI image generators (Midjourney / DALL-E / Gemini / SD) can't output true alpha
backgrounds, so we tell them to use a flat solid color (white / green / etc.)
and then cut it out. Naive chroma-key leaves an ugly halo of background-tinted
pixels along the silhouette — this tool eliminates the halo via a 3-stage pipeline:

```
raw AI image (with solid bg)
  └─ 1. Chroma-key (remove pixels close to bg color)
  └─ 2. Alpha erosion (shrink mask by N px, removes outermost polluted ring)
  └─ 3. Edge despill (un-premultiply to recover pure subject color on AA pixels)
  └─ 4. Soft feather (optional gaussian for natural blend)
clean RGBA PNG ✓
```

## Why not just rembg?

- **rembg (U²-Net AI)** is great for complex subjects (people, animals) but
  fails on:
  - Hollow shapes (e.g. ring frames where center should be transparent)
  - Anything where subject overlaps the bg color
- **chroma-key + despill** is deterministic, handles hollows correctly, and
  gives sharper edges — but only works when you control the bg color.

This tool does both:
- **Chroma+despill mode** (default): for AI-generated images with solid bg
- **AI mode** (`--ai`): falls back to rembg for complex subjects

## Install

```bash
pip install auto-cutout
# or from source:
git clone https://github.com/your-user/auto-cutout
cd auto-cutout && pip install -e .
```

Requirements: `Pillow`, `numpy`, optionally `rembg` for AI mode.

## Quick usage

### CLI

```bash
# Default: white bg, automatic clean
auto-cutout input.png output.png

# Specify bg color
auto-cutout input.png output.png --bg green
auto-cutout input.png output.png --bg "#00FF00"

# Tweak parameters
auto-cutout input.png output.png --tolerance 60 --erode 3 --feather 1.0

# AI mode for complex subjects (humans, animals)
auto-cutout portrait.png clean.png --ai

# Batch
auto-cutout in_dir/ out_dir/ --recursive
```

### Python API

```python
from auto_cutout import cutout

# Single image
cutout("raw.png", "clean.png", bg="white")

# Custom parameters
cutout(
    "raw.png", "clean.png",
    bg=(0, 255, 0),          # explicit RGB
    chroma_tolerance=60,     # how close to bg to remove (0-441)
    erode_px=2,              # shrink mask by N pixels
    feather_radius=0.6,      # gaussian blur radius on alpha
)

# AI mode (rembg)
from auto_cutout import ai_cutout
ai_cutout("portrait.png", "clean.png")

# Combined: try chroma first, AI fallback
from auto_cutout import smart_cutout
smart_cutout("any.png", "clean.png", prefer="chroma")
```

## Tuning guide

| Issue | Adjust |
|-------|--------|
| Halo / fringe still visible | ↑ `erode_px` (try 3-4) |
| Subject edges look chewed | ↓ `erode_px` (try 0-1), ↑ `feather_radius` |
| Background color partly remains | ↑ `chroma_tolerance` (try 60-80) |
| Light parts of subject get removed | ↓ `chroma_tolerance` (try 30-40), use green bg instead of white |
| Pixel art looks blurred | `feather_radius=0` to keep hard edges |
| Hollow center needs transparency | Use chroma mode (not AI mode) |

## Recommended background colors

Choose the bg that DOESN'T overlap with your subject:

| Subject color | Best bg | Reason |
|---------------|---------|--------|
| Dark wood / brown / red | **white** `#FFFFFF` | High contrast |
| White robes / pale | **green** `#00FF00` | Chroma green never in xianxia palette |
| Multi-color characters | **black** `#000000` + AI mode | rembg handles complex edges |
| Pink / red items | **green** | white still works but rembg may confuse |

When using the bg in your AI generation prompt, ALSO tell the AI to put a
**thin dark 1-2 px outline at the subject silhouette** — this gives the
chroma-key a hard edge to detect.

## Examples

See [examples/](examples/) for before/after pairs.

## How the despill works

The "halo" pixels along the silhouette are anti-aliased — they're a mix of
subject color × alpha + bg color × (1 - alpha). The math:

```
observed_rgb = subject_rgb * alpha + bg_rgb * (1 - alpha)
```

So we recover the pure subject by un-premultiplying:

```
subject_rgb = (observed_rgb - bg_rgb * (1 - alpha)) / alpha
```

For pixels where alpha is partial (the anti-aliased edge), this restores the
true subject color, removing the bg tint that caused the halo.

## License

MIT — see [LICENSE](LICENSE).

## Contributing

PRs welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) if you want to add
new bg-detection heuristics or improve the despill model.
