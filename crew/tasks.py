from crewai import Task

from crew.agents import (
    activity_analyst,
    report_generator,
    screen_analyst,
    wellbeing_analyst,
)

analyze_screenshots_task = Task(
    description=(
        "Use the analyze_screenshots tool to fetch and analyze all of today's screenshots. "
        "Identify: the types of work done, major tasks or projects visible, and any obvious "
        "distractions or off-task content. Group findings into time-based work sessions."
    ),
    expected_output=(
        "A structured list of work sessions inferred from screenshots, each with a time range, "
        "task category (coding/communication/browsing/media/other), and brief description."
    ),
    agent=screen_analyst,
)

analyze_activity_task = Task(
    description=(
        "Use get_activity_summary and get_idle_periods tools to fetch today's app usage and breaks. "
        "Calculate: total focused work time, top 5 apps by time, context-switch frequency per hour, "
        "and whether idle/break distribution follows healthy patterns (e.g. a break every 90 min)."
    ),
    expected_output=(
        "Focus metrics including: deep work hours, top apps with time spent, context switches per hour, "
        "break count, total idle time, and a verdict on focus quality (poor/fair/good)."
    ),
    agent=activity_analyst,
)

analyze_wellbeing_task = Task(
    description=(
        "Use get_mood_logs and get_idle_periods tools to analyze energy patterns and rest today. "
        "Determine: the energy trend across the day (rising/falling/stable/volatile), "
        "whether low-energy periods coincided with insufficient breaks, "
        "and the overall burnout risk level (low/medium/high)."
    ),
    expected_output=(
        "Wellbeing assessment: energy curve narrative, burnout risk level with rationale, "
        "and rest adequacy verdict."
    ),
    agent=wellbeing_analyst,
)

generate_report_task = Task(
    description=(
        "Using all findings from the three specialist agents, produce a complete Markdown daily "
        "productivity report for {date}. Use exactly this structure:\n\n"
        "## 📅 Daily Productivity Report — {date}\n\n"
        "### 🧠 What You Worked On\n"
        "(Work sessions with time ranges and task types from screenshot analysis)\n\n"
        "### ⏱️ Focus & Activity Breakdown\n"
        "(App usage, deep work time, context-switch rate, break distribution)\n\n"
        "### 💚 Wellbeing & Energy\n"
        "(Energy curve, mood check-in summary, burnout risk level)\n\n"
        "### ⚠️ Warnings\n"
        "(Only include if there are genuine concerns; leave blank otherwise)\n\n"
        "### ✅ Top 3 Recommendations\n"
        "(Specific, prioritized, immediately actionable — numbered list)\n"
    ),
    expected_output=(
        "A complete, well-formatted Markdown report with all 5 sections populated "
        "with data-driven, specific insights."
    ),
    agent=report_generator,
    context=[analyze_screenshots_task, analyze_activity_task, analyze_wellbeing_task],
)
