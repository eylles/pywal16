"""Generate a colorscheme using Wal Semantic."""

import logging
import sys

try:
    from wal_semantic import get as semantic_get
except ImportError:
    logging.error("Could not import wal-semantic for the semantic backend.")
    logging.error(
            "Install it in the same Python environment as wal:"
            " python -m pip install wal-semantic"
            )
    sys.exit(1)


def get(img, light=False, **kwargs):
    """Return the 16 slots from Wal Semantic
    without applying generic shading."""
    return semantic_get(img, light=light, **kwargs)
