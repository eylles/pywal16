"""
Generate a colorscheme using wallust.
"""

import logging
import shutil
import subprocess
import sys

from .. import colors
from .. import util


def gen_colors(img):
    """Generate a colorscheme using wallust."""
    cmd = ["wallust", "-s", "-T", "--no-hooks", "run", "--print-scheme"]
    return subprocess.check_output([*cmd, img]).splitlines()


def adjust(cols, light, **kwargs):
    """Create palette.
    :keyword-args:
    -    c16: use 16 colors through specified method
    -    semantize: modify palette to have semantic meaning
    """
    raw_colors = [*cols[0:]]
    raw_colors[1] = util.foxify_color(raw_colors[1],   1.75)
    raw_colors[1] = util.saturate_color(raw_colors[1], 0.85)
    raw_colors[9] = util.foxify_color(raw_colors[9],   1.75)
    raw_colors[9] = util.saturate_color(raw_colors[9], 0.85)

    return colors.generic_adjust(raw_colors, light, **kwargs)


def get(img, light=False, **kwargs):
    """Get colorscheme.
    :keyword-args:
    -    c16: use 16 colors through specified method
    -    semantize: modify palette to have semantic meaning
    """
    if not shutil.which("wallust"):
        logging.error("wallust wasn't found on your system.")
        logging.error("Try another backend. (wal --backend)")
        sys.exit(1)

    cols = [col.decode("UTF-8") for col in gen_colors(img)]
    return adjust(cols, light, **kwargs)
