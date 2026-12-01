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
    -    c16: use 16 colors through specified method - [ "lighten" | "darken" ]
    """
    if "c16" in kwargs:
        cols16 = kwargs["c16"]
    else:
        cols16 = False
    raw_colors = [*cols[0:]]
    raw_colors[1] = util.foxify_color(raw_colors[1],   1.75)
    raw_colors[1] = util.saturate_color(raw_colors[1], 0.85)
    raw_colors[9] = util.foxify_color(raw_colors[9],   1.75)
    raw_colors[9] = util.saturate_color(raw_colors[9], 0.85)

    return colors.generic_adjust(raw_colors, light, c16=cols16)


def get(img, light=False, **kwargs):
    """Get colorscheme.
    :keyword-args:
    -    c16: use 16 colors through specified method - [ "lighten" | "darken" ]
    """
    if "c16" in kwargs:
        cols16 = kwargs["c16"]
    else:
        cols16 = False
    if not shutil.which("wallust"):
        logging.error("wallust wasn't found on your system.")
        logging.error("Try another backend. (wal --backend)")
        sys.exit(1)

    cols = [col.decode("UTF-8") for col in gen_colors(img)]
    return adjust(cols, light, c16=cols16)
