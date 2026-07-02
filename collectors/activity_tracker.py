import subprocess
import time
from datetime import datetime

from config.settings import Intervals
from db.database import execute

# AppleScript that returns "AppName|WindowTitle" for the frontmost app
_SCRIPT = """
tell application "System Events"
    set frontApp to first application process whose frontmost is true
    set appName to name of frontApp
    try
        set winTitle to name of front window of frontApp
    on error
        set winTitle to ""
    end try
    return appName & "|" & winTitle
end tell
"""


def _get_active_window() -> tuple[str, str]:
    """Return (app_name, window_title) of the current frontmost application."""
    result = subprocess.run(
        ["osascript", "-e", _SCRIPT],
        capture_output=True, text=True, timeout=5
    )
    parts = result.stdout.strip().split("|", 1)
    app   = parts[0].strip()
    title = parts[1].strip() if len(parts) > 1 else ""
    return app, title


def run():
    """Log the active window to DB every ACTIVITY_SECONDS."""
    while True:
        try:
            app, title = _get_active_window()
            if app:
                execute(
                    """INSERT INTO activity_logs
                       (app_name, window_title, timestamp, duration_seconds)
                       VALUES (?, ?, ?, ?)""",
                    (app, title, datetime.now().isoformat(), Intervals.ACTIVITY_SECONDS)
                )
        except Exception as e:
            print(f"[activity_tracker] {e}")

        time.sleep(Intervals.ACTIVITY_SECONDS)
