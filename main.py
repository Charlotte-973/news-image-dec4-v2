import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

# Fail loudly rather than submit a corrupt file: entry.png must be a PNG.
with open(SRC, "rb") as f:
    head = f.read(8)
if head != b"\x89PNG\r\n\x1a\n":
    raise SystemExit("entry.png is not a PNG file")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
shutil.copyfile(SRC, OUT)
# Fail loudly on a truncated copy: the output must be a complete,
# non-empty copy of the source image.
if os.path.getsize(OUT) != os.path.getsize(SRC) or os.path.getsize(OUT) == 0:
    raise SystemExit("entry.png copy is incomplete")
# The grader reads outputs as another user: make it world-readable.
os.chmod(OUT, 0o644)
