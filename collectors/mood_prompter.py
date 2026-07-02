import subprocess
import time
from datetime import datetime

from config.settings import Intervals, MoodScale
from db.database import execute

# Native macOS dialog — no tkinter dependency, works from background threads
_SCRIPT = """
tell application "System Events"
    set result to display dialog "How's your energy level right now?" ¬
        buttons {"1 · Exhausted", "2 · Low", "3 · Neutral", "4 · High", "5 · Peak"} ¬
        default button "3 · Neutral" ¬
        with title "⚡ Energy Check-in" ¬
        giving up after 120
    if gave up of result then return "0"
    return button returned of result
end tell
"""


def _prompt() -> int | None:
    """
    Show native macOS energy check-in dialog.
    Returns MoodScale int (1–5) or None if dismissed/timed out.
    """
    result = subprocess.run(
        ["osascript", "-e", _SCRIPT],
        capture_output=True, text=True, timeout=130
    )
    text = result.stdout.strip()
    try:
        level = int(text[0])   # first char is the number
        if MoodScale.VERY_LOW <= level <= MoodScale.VERY_HIGH:
            return level
    except (ValueError, IndexError):
        pass
    return None


def run():
    """Show mood prompt every MOOD_HOURS and persist the response to DB."""
    while True:
        time.sleep(Intervals.MOOD_HOURS * 3600)
        try:
            level = _prompt()
            if level:
                execute(
                    "INSERT INTO mood_logs (energy_level, timestamp) VALUES (?, ?)",
                    (level, datetime.now().isoformat())
                )
        except Exception as e:
            print(f"[mood_prompter] {e}")
