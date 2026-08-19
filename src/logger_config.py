"""Logging setup for the warehouse agent.

Every log record needs to land in two places at once: the terminal (for the
demo recording) and a small in-memory feed that the renderer draws as an
on-screen live-log panel. `setup_logger()` wires both up on a single logger
and hands back the feed so `main.py` can pull recent lines each frame.
"""

import logging
import sys
from collections import deque


class FeedHandler(logging.Handler):
    """In-memory logging handler backed by a bounded deque.

    Keeps only the most recent `maxlen` formatted messages, which is exactly
    what an on-screen live-log panel with limited vertical space needs.
    """

    def __init__(self, maxlen=14):
        super().__init__()
        self._lines = deque(maxlen=maxlen)

    def emit(self, record):
        try:
            msg = self.format(record)
        except Exception:
            self.handleError(record)
            return
        self._lines.append(msg)

    def lines(self):
        """Return recent messages as a list of strings, oldest first."""
        return list(self._lines)


def setup_logger(feed_capacity=14):
    """Configure the shared logger and return (logger, feed).

    `feed` is the FeedHandler instance -- call `feed.lines()` to get the
    strings the renderer should draw in the live log panel.
    """
    logger = logging.getLogger("warehouse")
    logger.setLevel(logging.DEBUG)

    # Re-running setup_logger() in the same process (e.g. re-importing main
    # during dev, or tests) would otherwise stack duplicate handlers and
    # double every log line.
    logger.handlers.clear()
    logger.propagate = False

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(
        logging.Formatter(fmt="%(asctime)s [%(levelname)s] %(message)s",
                           datefmt="%H:%M:%S")
    )
    logger.addHandler(stream_handler)

    feed = FeedHandler(maxlen=feed_capacity)
    feed.setFormatter(logging.Formatter(fmt="%(message)s"))
    logger.addHandler(feed)

    return logger, feed
