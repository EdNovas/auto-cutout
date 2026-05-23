"""CLI entry point: `auto-cutout input.png output.png [options]`."""

from __future__ import annotations
import argparse
import sys
from pathlib import Path

from .pipeline import cutout, smart_cutout


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="auto-cutout",
        description="Automated background removal with edge halo cleanup.",
    )
    p.add_argument("input", help="input image (or directory if --recursive)")
    p.add_argument("output", help="output image (or directory)")
    p.add_argument("--bg", default="white",
                   help="bg color to remove: white|green|magenta|black|#RRGGBB (default: white)")
    p.add_argument("--tolerance", type=int, default=50,
                   help="chroma-key tolerance 0-441 (default: 50)")
    p.add_argument("--erode", type=int, default=2,
                   help="alpha erosion in px (default: 2)")
    p.add_argument("--feather", type=float, default=0.6,
                   help="alpha gaussian feather in px (default: 0.6, 0 = hard)")
    p.add_argument("--ai", action="store_true",
                   help="use AI (rembg) instead of chroma-key, for complex subjects")
    p.add_argument("--recursive", "-r", action="store_true",
                   help="process all .png in input dir -> output dir")
    p.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    return p


def _process_one(args, src: Path, dst: Path) -> bool:
    try:
        if args.ai:
            smart_cutout(src, dst, prefer="ai")
        else:
            cutout(src, dst,
                   bg=args.bg, chroma_tolerance=args.tolerance,
                   erode_px=args.erode, feather_radius=args.feather)
        print(f"OK  {src.name} -> {dst}")
        return True
    except Exception as e:
        print(f"ERR {src.name}: {e}", file=sys.stderr)
        return False


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    inp, outp = Path(args.input), Path(args.output)

    if args.recursive:
        if not inp.is_dir():
            print(f"error: --recursive needs a directory input, got: {inp}", file=sys.stderr)
            return 2
        outp.mkdir(parents=True, exist_ok=True)
        files = sorted(inp.rglob("*.png"))
        ok = sum(_process_one(args, f, outp / f.relative_to(inp)) for f in files)
        print(f"\n{ok}/{len(files)} processed")
        return 0 if ok == len(files) else 1

    if inp.is_dir():
        print(f"error: input is a directory but --recursive not given", file=sys.stderr)
        return 2
    return 0 if _process_one(args, inp, outp) else 1


if __name__ == "__main__":
    sys.exit(main())
