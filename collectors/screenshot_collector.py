import time
from datetime import datetime
from pathlib import Path

import mss
import mss.tools

from config.settings import SCREENSHOTS_DIR, Intervals
from db.database import execute


def _capture() -> Path:
    """Capture primary monitor, save as PNG, return saved filepath."""
    filename  = datetime.now().strftime("%Y%m%d_%H%M%S") + ".png"
    filepath  = SCREENSHOTS_DIR / filename

    with mss.mss() as sct:
        monitor    = sct.monitors[1]          # index 1 = primary display
        screenshot = sct.grab(monitor)
        mss.tools.to_png(screenshot.rgb, screenshot.size, output=str(filepath))

    return filepath


def run():
    """Capture screen every SCREENSHOT_MINUTES and log the filepath to DB."""
    while True:
        try:
            filepath = _capture()
            execute(
                "INSERT INTO screenshots (filepath, timestamp) VALUES (?, ?)",
                (str(filepath), datetime.now().isoformat())
            )
        except Exception as e:
            print(f"[screenshot_collector] {e}")

        time.sleep(Intervals.SCREENSHOT_MINUTES * 60)
