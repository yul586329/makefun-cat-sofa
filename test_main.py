"""Verify entry.png exists, is a real 1200x900 PNG, and is not blank."""
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "entry.png")


def test_entry_png():
    # Regenerate from main.py so the test proves the program itself works.
    subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                   cwd=HERE, check=True, capture_output=True, text=True)
    assert os.path.isfile(PNG), "entry.png was not created"
    size = os.path.getsize(PNG)
    assert size > 10_000, f"entry.png suspiciously small: {size} bytes"
    with open(PNG, "rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    img = Image.open(PNG)
    img.verify()
    img = Image.open(PNG).convert("RGB")
    assert img.size == (1200, 900), f"expected 1200x900, got {img.size}"
    colors = img.getcolors(maxcolors=1_000_000)
    assert colors and len(colors) > 200, "image looks blank/flat"
    # Spot-check key regions are painted (sofa teal, cat orange, rug red).
    def near(px, target, tol=60):
        return all(abs(a - b) <= tol for a, b in zip(px, target))
    assert near(img.getpixel((400, 420)), (62, 150, 150)), "sofa missing"
    assert near(img.getpixel((930, 580)), (240, 160, 76)), "cat missing"
    assert near(img.getpixel((600, 790)), (214, 96, 84)), "rug missing"
    print(f"OK entry.png {img.size[0]}x{img.size[1]} {size} bytes "
          f"{len(colors)} colors")


if __name__ == "__main__":
    test_entry_png()
