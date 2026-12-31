"""Verify the temporary upstream Pillow fix and the renderer's required features."""
from __future__ import annotations

import json
from importlib.metadata import distribution

SOURCE_SHA = "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08"
ARCHIVE_SHA256 = "df52016021bf423b62e56a09d5feb303d3ff429c320df4b2dbe7dff6bff25e05"
SOURCE_URL = f"https://github.com/python-pillow/Pillow/archive/{SOURCE_SHA}.tar.gz"
VERSION = "13.1.0.dev0"


def verify_provenance() -> None:
    dist = distribution("Pillow")
    if dist.version != VERSION:
        raise RuntimeError(f"Unexpected Pillow version: {dist.version!r}")
    direct_url = json.loads(dist.read_text("direct_url.json") or "{}")
    archive = direct_url.get("archive_info", {})
    if direct_url.get("url") != SOURCE_URL:
        raise RuntimeError("Pillow must originate from the pinned upstream source archive")
    if archive.get("hashes", {}).get("sha256") != ARCHIVE_SHA256:
        raise RuntimeError("Pillow source archive SHA-256 does not match the approved fix")


def verify_regression() -> None:
    """Run only after verifying provenance; exercise the two fixed integer operations."""
    from PIL import Image, ImageMath, features

    for feature in ("jpg", "zlib", "freetype2"):
        if not features.check(feature):
            raise RuntimeError(f"Pillow renderer is missing {feature}")
    image = Image.new("I", (1, 1), -(2**31))
    divisor = Image.new("I", (1, 1), -1)
    quotient = ImageMath.lambda_eval(lambda args: args["a"] / args["b"], a=image, b=divisor)
    remainder = ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=image, b=divisor)
    if quotient.getpixel((0, 0)) != -(2**31) or remainder.getpixel((0, 0)) != 0:
        raise RuntimeError("Pillow upstream integer arithmetic regression failed")


def main() -> None:
    verify_provenance()
    verify_regression()
    print("Verified Pillow upstream archive, JPEG/PNG/FreeType and fixed integer arithmetic")


if __name__ == "__main__":
    main()
