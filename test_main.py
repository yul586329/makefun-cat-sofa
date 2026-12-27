import os, subprocess, sys, tempfile, unittest
from pathlib import Path

from PIL import Image


class EntryImageTest(unittest.TestCase):
    def test_writes_png_of_expected_size(self):
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, "MAKEFUN_OUTPUT_DIR": d}
            r = subprocess.run([sys.executable, "-P", "-s", "main.py"],
                               check=True, capture_output=True, text=True, env=env)
            self.assertIn("entry.png", r.stdout)
            path = Path(d) / "entry.png"
            self.assertTrue(path.is_file())
            self.assertGreater(path.stat().st_size, 20000)
            with Image.open(path) as img:
                self.assertEqual(img.format, "PNG")
                self.assertEqual(img.size, (1200, 900))
                # a real scene, not a blank canvas
                self.assertGreater(len(img.convert("RGB").getcolors(1 << 22)), 500)


if __name__ == "__main__":
    unittest.main()
