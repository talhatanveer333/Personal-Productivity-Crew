from datetime import date

from crewai import Crew, Process

from config.settings import REPORTS_DIR
from crew.agents import (
    activity_analyst,
    report_generator,
    screen_analyst,
    wellbeing_analyst,
)
from crew.tasks import (
    analyze_activity_task,
    analyze_screenshots_task,
    analyze_wellbeing_task,
    generate_report_task,
)


class ProductivityCrew:
    """Orchestrates end-of-day productivity analysis and report generation."""

    def __init__(self):
        self._crew = Crew(
            agents=[screen_analyst, activity_analyst, wellbeing_analyst, report_generator],
            tasks=[
                analyze_screenshots_task,
                analyze_activity_task,
                analyze_wellbeing_task,
                generate_report_task,
            ],
            process=Process.sequential,
            verbose=False,
        )

    def run(self) -> str:
        """
        Kick off the crew with today's date, write the Markdown report,
        and return the saved filepath as a string.
        """
        today       = date.today()
        date_label  = today.strftime("%B %d, %Y")

        result      = self._crew.kickoff(inputs={"date": date_label})

        report_path = REPORTS_DIR / f"report_{today.isoformat()}.md"
        report_path.write_text(str(result))

        return str(report_path)
