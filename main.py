"""Copy the pre-rendered front page to the grader output directory.

Standard library only: the grader runs with no third-party packages, so
this entrypoint must not import PIL, numpy or anything else outside the
standard library. The image itself is rendered at build time by gen.py
and committed as entry.png; this program only copies it.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")


def main():
    # Fail loudly if the render step was skipped: a missing entry.png
    # should never silently produce an empty output directory.
    if not os.path.isfile(SRC):
        raise SystemExit("entry.png missing: run gen.py first")
    parent = os.path.dirname(DST)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # Byte-identical copy; the grader hashes the output against entry.png.
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o644)


if __name__ == "__main__":
    main()
