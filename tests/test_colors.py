"""Test imagemagick functions."""

import tempfile
import unittest

from pywal import colors
from pywal import theme


class TestGenColors(unittest.TestCase):
    """Test the gen_colors functions."""

    def test_gen_colors(self):
        """> Generate a colorscheme."""
        result = colors.get("tests/test_files/test.jpg")
        self.assertEqual(len(result["colors"]["color0"]), 7)

    def test_color_import(self):
        """> Read colors from a file."""
        result = colors.file("tests/test_files/test_file.json")
        self.assertEqual(result["colors"]["color0"], "#1F211E")

    def test_color_import_no_wallpaper(self):
        """> Read colors from a file without a wallpaper."""
        result = colors.file("tests/test_files/test_file2.json")
        self.assertEqual(result["wallpaper"], "None")

    def test_color_import_no_alpha(self):
        """> Read colors from a file without an alpha."""
        result = colors.file("tests/test_files/test_file2.json")
        self.assertEqual(result["alpha"], "100")

    def test_color_import_no_checkum(self):
        """> Read checksum from a file with no checksum"""
        result = colors.file("tests/test_files/test_file.json")
        self.assertEqual(result["checksum"], "None")

    def test_gen_colors_checksum(self):
        """> Generate a colorscheme with the wallpaper's checksum"""
        result = colors.get("tests/test_files/test.jpg")
        self.assertEqual(len(result["checksum"]), 32)

    def test_semantize_modes(self):
        """> Semantize palette across all modes without altering 0, 7, 8, 15.
        """
        modes = ("accent", "alternate", "average", "mean", "median", "reorder")
        with tempfile.TemporaryDirectory() as cache:
            base = colors.get("tests/test_files/test.jpg", cache_dir=cache)
            for mode in modes:
                with self.subTest(mode=mode):
                    result = colors.get(
                        "tests/test_files/test.jpg",
                        cache_dir=cache,
                        semantize=mode,
                    )
                    for idx in (0, 7, 8, 15):
                        self.assertEqual(
                            result["colors"][f"color{idx}"],
                            base["colors"][f"color{idx}"],
                        )
                    for slot in range(1, 7):
                        self.assertEqual(
                            result["colors"][f"color{slot}"],
                            result["colors"][f"color{slot + 8}"],
                        )

    def test_semantize_reorder_mapping(self):
        """> Reorder places scrambled primary hues
        into their canonical ANSI slots."""
        scrambled = [
            "#101010",  # 0: bg
            "#00ffff",  # 1 -> should move to 6 (cyan)
            "#ff00ff",  # 2 -> should move to 5 (magenta)
            "#0000ff",  # 3 -> should move to 4 (blue)
            "#ffff00",  # 4 -> should move to 3 (yellow)
            "#00ff00",  # 5 -> should move to 2 (green)
            "#ff0000",  # 6 -> should move to 1 (red)
            "#d0d0d0",  # 7: fg
            "#505050",  # 8: bright black
            "#00ffff", "#ff00ff", "#0000ff", "#ffff00", "#00ff00", "#ff0000",
            "#ffffff",  # 15: bright white
        ]
        reordered = colors.semantize_palette(scrambled.copy(), mode="reorder")
        self.assertEqual(
            reordered[1:7],
            ["#ff0000", "#00ff00", "#ffff00", "#0000ff", "#ff00ff", "#00ffff"],
        )
        self.assertEqual(reordered[9:15], reordered[1:7])

    def test_semantize_with_cols16_and_theme(self):
        """> Combine semantize with cols16 shading and theme files."""
        with tempfile.TemporaryDirectory() as cache:
            result = colors.get(
                "tests/test_files/test.jpg",
                cache_dir=cache,
                semantize="accent",
                c16="darken",
            )
            self.assertNotEqual(
                    result["colors"]["color1"], result["colors"]["color9"]
                    )

        themed = theme.file(
                "tests/test_files/test_file.json", semantize="reorder"
                )
        self.assertEqual(themed["colors"]["color0"], "#1F211E")
        self.assertEqual(
                themed["colors"]["color1"], themed["colors"]["color9"]
                )


if __name__ == "__main__":
    unittest.main()
