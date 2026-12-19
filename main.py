"""Validate the contest entry image and copy it to /output/entry.png.

Checks before copying:
- source file exists and is smaller than 1 MiB
- PNG signature is valid
- image dimensions are exactly 1024x1024 (read from the IHDR chunk)

After copying, verifies the output is byte-identical via SHA-256.
"""

import hashlib
import shutil
import struct
from pathlib import Path

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_png(path: Path) -> None:
    size = path.stat().st_size
    assert size < MAX_BYTES, f"entry.png is {size} bytes, must be < 1 MiB"

    with path.open("rb") as fh:
        header = fh.read(24)
    assert header[:8] == PNG_SIGNATURE, "entry.png is not a valid PNG file"
    # IHDR chunk: length(4) + type(4) + width(4) + height(4) after signature.
    assert header[12:16] == b"IHDR", "entry.png is missing its IHDR chunk"
    width, height = struct.unpack(">II", header[16:24])
    assert (width, height) == (EXPECTED_WIDTH, EXPECTED_HEIGHT), (
        f"entry.png is {width}x{height}, expected "
        f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
    )


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    assert source.is_file(), f"source image not found: {source}"
    validate_png(source)

    output_dir = Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    shutil.copyfile(source, destination)

    assert sha256_of(source) == sha256_of(destination), (
        "copied file does not match source (SHA-256 mismatch)"
    )
    print(f"OK: {destination} ({destination.stat().st_size} bytes, "
          f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT} PNG, hash verified)")


if __name__ == "__main__":
    main()
