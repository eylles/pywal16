"""Test the optional Wal Semantic backend."""

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from pywal import colors


WALLPAPER = str(Path(__file__).with_name("test_files") / "test.png")


class TestSemanticBackend(unittest.TestCase):
    """Test Pywal's public palette and dependency error."""

    @unittest.skipUnless(
            importlib.util.find_spec("wal_semantic"), "requires wal-semantic"
            )
    def test_exports_the_semantic_palette_in_both_modes(self):
        """Pywal keeps the 16 slots and special
        colors without re-shading them."""
        import wal_semantic

        with tempfile.TemporaryDirectory() as cache, patch.dict(os.environ):
            os.environ.pop("WAL_SEMANTIC_ROLES_FILE", None)
            for light in (False, True):
                with self.subTest(light=light):
                    result = colors.get(WALLPAPER, light=light, backend="semantic",
                                        cache_dir=cache, c16="lighten")
                    expected = wal_semantic.get(WALLPAPER, light=light)
                    self.assertEqual(list(result["colors"].values()), expected)
                    self.assertEqual(result["special"], {
                        "background": expected[0],
                        "foreground": expected[15],
                        "cursor": expected[15],
                    })

    def test_missing_dependency_does_not_fall_back_to_wal(self):
        """A Python process without site packages
        exits with an installation hint."""
        with tempfile.TemporaryDirectory() as cache:
            result = subprocess.run(
                [sys.executable, "-S", "-c",
                 "import sys; from pywal import colors; "
                 "colors.get(sys.argv[1], backend='semantic', cache_dir=sys.argv[2])",
                 WALLPAPER, cache],
                capture_output=True, text=True, timeout=10, check=False,
            )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("python -m pip install wal-semantic", result.stderr)
