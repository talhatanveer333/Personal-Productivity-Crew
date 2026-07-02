import threading

from collectors import activity_tracker, input_monitor, mood_prompter, screenshot_collector
from db.database import cleanup_old_data, init_db

_COLLECTORS = [
    ("screenshot_collector", screenshot_collector.run),
    ("activity_tracker",     activity_tracker.run),
    ("input_monitor",        input_monitor.run),
    ("mood_prompter",        mood_prompter.run),
]


def main():
    # Initialise DB schema and purge data older than retention window
    init_db()
    cleanup_old_data()
    print("🗄️  Database ready.")

    threads = []
    for name, target in _COLLECTORS:
        t = threading.Thread(target=target, name=name, daemon=True)
        t.start()
        threads.append(t)
        print(f"▶  {name} started")

    print("\n✅ All collectors running. Press Ctrl+C to stop.\n")

    try:
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down collectors.")


if __name__ == "__main__":
    main()
