from db.database import init_db
from crew.crew import ProductivityCrew


def main():
    init_db()   # no-op if already initialised
    print("🚀 Running end-of-day productivity analysis...\n")

    crew        = ProductivityCrew()
    report_path = crew.run()

    print(f"\n📄 Report saved → {report_path}")


if __name__ == "__main__":
    main()
