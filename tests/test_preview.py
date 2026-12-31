"""Test the CLI preview without changing the active theme."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestPreview(unittest.TestCase):
    """The CLI previews candidate colors, not the terminal's active palette."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cache = self.root / "cache"
        self.cache.mkdir()
        self.config = self.root / "config"
        self.env = {
            **os.environ,
            "HOME": str(self.root),
            "USERPROFILE": str(self.root),
            "XDG_CONFIG_HOME": str(self.config),
            "PYWAL_CACHE_DIR": str(self.cache),
            "NO_FUN": "1",
            "EASTEREGGS": "0",
        }
        self.active = {
            "wal": "current-image.png",
            "last_used_theme": "current-theme.json",
            "colors.json": "current palette",
            "sequences": "current sequences",
            "colors.sh": "current template",
        }
        for name, value in self.active.items():
            (self.cache / name).write_text(value, encoding="utf-8")

    def run_preview(self, *args):
        # Skip system-wide application operations even if the preview regresses.
        result = subprocess.run(
            [sys.executable, "-m", "pywal", "--preview", "-n", "-s", "-e", "-t", *args],
            env=self.env,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout

    def assert_active_unchanged(self):
        for name, value in self.active.items():
            self.assertEqual((self.cache / name).read_text(encoding="utf-8"), value)
        self.assertEqual(
            {path.name for path in self.cache.iterdir()} - {"schemes"},
            set(self.active),
        )
        self.assertFalse(
            (self.config / "wal/colorschemes/dark/preview-only.json").exists()
        )

    def assert_palette(self, output, colors):
        expected = [
            tuple(bytes.fromhex(colors[f"color{i}"].lstrip("#")))
            for i in range(16)
        ]
        actual = [
            tuple(map(int, rgb))
            for rgb in re.findall(r"\x1b\[48;2;(\d+);(\d+);(\d+)m", output)
        ]
        self.assertEqual(actual, expected)
        self.assertNotIn("\x1b]", output)  # No OSC palette updates.
        self.assert_active_unchanged()

    def test_preview_current(self):
        output = self.run_preview()
        self.assertIn("Current colorscheme:", output)
        self.assertIn("\x1b[40m", output)
        self.assertNotIn("\x1b[48;2;", output)
        self.assert_active_unchanged()

    def write_candidate(self, path):
        palette = {f"color{i}": f"#{i:02x}3456" for i in range(16)}
        theme = {
            "colors": palette,
            "special": {
                "background": palette["color0"],
                "foreground": palette["color15"],
                "cursor": palette["color15"],
            },
        }
        path.write_text(json.dumps(theme), encoding="utf-8")
        return palette

    def test_preview_theme_with_overrides(self):
        path = self.root / "candidate.json"
        palette = self.write_candidate(path)
        output = self.run_preview(
            "--theme", str(path), "-b", "123456", "--fg", "fedcba", "-p", "preview-only"
        )
        palette["color0"] = "#123456"
        palette["color15"] = "#fedcba"
        self.assert_palette(output, palette)

    def test_preview_saved_theme(self):
        path = self.cache / "colors.json"
        palette = self.write_candidate(path)
        self.active["colors.json"] = path.read_text(encoding="utf-8")
        self.assert_palette(self.run_preview("-R"), palette)

    def test_preview_does_not_call_application_functions(self):
        # Exercise main with the normal application flags enabled, but replace
        # every system-changing entry point so a regression cannot affect the host.
        path = self.root / "candidate.json"
        palette = self.write_candidate(path)
        probe = """
from contextlib import ExitStack
from unittest.mock import patch
from pywal import __main__ as cli
with ExitStack() as stack:
    for target in (
        "wallpaper.change", "sequences.send", "export.every", "reload.env",
        "theme.save", "util.disown",
    ):
        stack.enter_context(patch(
            "pywal.__main__." + target,
            side_effect=AssertionError(target + " called in preview"),
        ))
    cli.main()
"""
        result = subprocess.run(
            [sys.executable, "-c", probe, "--preview", "--theme", str(path),
             "-p", "preview-only", "-o", "never-run"],
            env=self.env,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assert_palette(result.stdout, palette)

    @unittest.skipUnless(
        shutil.which("magick") or shutil.which("convert"), "requires ImageMagick"
    )
    def test_preview_generated_image_and_cached_repeat(self):
        image = self.root / "candidate.ppm"
        swatches = [
            (i * 17, (i * 53) % 256, (i * 91) % 256)
            for i in range(16)
        ]
        pixels = bytes(
            color
            for y in range(64)
            for x in range(64)
            for color in swatches[(y // 16) * 4 + x // 16]
        )
        image.write_bytes(b"P6\n64 64\n255\n" + pixels)
        args = ("-i", str(image), "--backend", "wal", "-p", "preview-only")
        first = self.run_preview(*args)
        schemes = list((self.cache / "schemes").glob("*.json"))
        self.assertEqual(len(schemes), 1)
        generated = json.loads(schemes[0].read_text(encoding="utf-8"))["colors"]
        self.assert_palette(first, generated)
        second = self.run_preview(*args)
        self.assertIn("Found cached colorscheme.", second)
        self.assert_palette(second, generated)
        # -w is also a preview source; it must leave the last wallpaper alone.
        self.active["wal"] = str(image)
        (self.cache / "wal").write_text(str(image), encoding="utf-8")
        self.assert_palette(self.run_preview("-w", "--backend", "wal"), generated)
