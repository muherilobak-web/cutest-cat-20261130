"""Entry point for the make.fun image bounty.

Runs the procedural drawing in draw.py and writes /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png). If drawing raises for any reason,
falls back to copying the pre-rendered entry.png committed in this repo.

Deterministic: no randomness, no time, no network, no external assets.
Standard library + PIL only.
"""
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    repo_dir = Path(__file__).resolve().parent

    try:
        from draw import draw

        img = draw()
        img.save(out_path, "PNG", optimize=True)
    except Exception:
        src = repo_dir / "entry.png"
        shutil.copyfile(src, out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
