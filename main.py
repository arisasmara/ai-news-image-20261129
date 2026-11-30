"""Entry-point copier for the make.fun news-image-20261129 entry.

The grader runs this file from a different working directory with
MAKEFUN_BOT_DIR (repo root) and MAKEFUN_OUTPUT_DIR set. It copies the
pre-rendered entry.png into the output directory and nothing else.
Standard library only. Dotfiles are never copied.
"""

import os
import shutil
from pathlib import Path


def main():
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if not bot_dir:
        bot_dir = Path(__file__).resolve().parent
    else:
        bot_dir = Path(bot_dir)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    src = Path(bot_dir) / "entry.png"
    if src.name.startswith("."):
        raise SystemExit("refusing to copy a dotfile")
    if not src.is_file():
        raise SystemExit("entry.png not found in %s" % bot_dir)
    shutil.copyfile(src, out_dir / "entry.png")


if __name__ == "__main__":
    main()
