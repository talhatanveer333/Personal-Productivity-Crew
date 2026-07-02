import threading
import time
from datetime import datetime

from pynput import keyboard, mouse

from config.settings import Intervals
from db.database import execute

_last_input  = datetime.now()
_idle_start  = None
_lock        = threading.Lock()


def _on_input(*_):
    """Reset idle state on any keyboard or mouse event."""
    global _last_input, _idle_start

    with _lock:
        now = datetime.now()

        if _idle_start is not None:
            # User returned from idle — persist the completed idle period
            duration = int((now - _idle_start).total_seconds())
            execute(
                """INSERT INTO idle_periods (start_time, end_time, duration_seconds)
                   VALUES (?, ?, ?)""",
                (_idle_start.isoformat(), now.isoformat(), duration)
            )
            _idle_start = None

        _last_input = now


def _idle_watcher():
    """Background thread: marks start of idle if no input for IDLE_THRESHOLD_SECONDS."""
    global _idle_start

    while True:
        time.sleep(30)   # poll every 30 s
        with _lock:
            elapsed = (datetime.now() - _last_input).total_seconds()
            if elapsed >= Intervals.IDLE_THRESHOLD_SECONDS and _idle_start is None:
                _idle_start = _last_input


def run():
    """Start keyboard + mouse listeners and the idle watcher thread."""
    threading.Thread(target=_idle_watcher, daemon=True, name="idle_watcher").start()

    kb = keyboard.Listener(on_press=_on_input)
    ms = mouse.Listener(
        on_move=_on_input,
        on_click=_on_input,
        on_scroll=_on_input
    )

    kb.start()
    ms.start()
    kb.join()
    ms.join()
