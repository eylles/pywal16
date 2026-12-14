"""
Generate a colorscheme using modern_colorthief.
"""

import logging
import sys

try:
    import modern_colorthief

except ImportError:
    logging.error("modern_colorthief wasn't found on your system.")
    logging.error("Try another backend. (wal --backend)")
    sys.exit(1)

from .. import util
from .. import colors


def gen_colors(img):
    """Ask backend to generate 16 colors."""
    raw_colors = modern_colorthief.get_palette(img, 16)

    return [util.rgb_to_hex(color) for color in raw_colors]


def adjust(cols, light, **kwargs):
    """Create palette.
    :keyword-args:
    -    c16: use 16 colors through specified method
    -    semantize: modify palette to have semantic meaning
    """
    cols.sort(key=util.rgb_to_yiq)
    raw_colors = [*cols, *cols]
    raw_colors[0] = util.darken_color(cols[0], 0.80)

    return colors.generic_adjust(raw_colors, light, **kwargs)


def get(img, light=False, **kwargs):
    """Get colorscheme.
    :keyword-args:
    -    c16: use 16 colors through specified method
    -    semantize: modify palette to have semantic meaning
    """
    cols = gen_colors(img)
    return adjust(cols, light, **kwargs)
