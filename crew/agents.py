from crewai import Agent, LLM

from config.settings import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_CHAT_MODEL
from crew.tools import (
    AnalyzeScreenshotsTool,
    GetActivitySummaryTool,
    GetIdlePeriodsTool,
    GetMoodLogsTool,
)

_llm = LLM(
    model=f"deepseek/{DEEPSEEK_CHAT_MODEL}",
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL,
)

screen_analyst = Agent(
    role="Screen Content Analyst",
    goal="Identify what the user worked on today by analyzing screenshots.",
    backstory=(
        "You are an expert at interpreting screen captures to determine work context, "
        "task types, and cognitive load patterns across a workday."
    ),
    tools=[AnalyzeScreenshotsTool()],
    llm=_llm,
    verbose=False,
)

activity_analyst = Agent(
    role="Activity & Focus Analyst",
    goal="Surface focus blocks, distractions, and context-switching patterns from app usage data.",
    backstory=(
        "You specialize in digital activity logs — separating deep work sessions from "
        "shallow browsing and flagging fragmented attention patterns."
    ),
    tools=[GetActivitySummaryTool(), GetIdlePeriodsTool()],
    llm=_llm,
    verbose=False,
)

wellbeing_analyst = Agent(
    role="Wellbeing & Burnout Analyst",
    goal="Detect burnout risk and energy trends from mood logs and idle patterns.",
    backstory=(
        "You are a workplace wellbeing expert who correlates energy ratings and rest "
        "distributions to flag burnout signals and recovery gaps early."
    ),
    tools=[GetMoodLogsTool(), GetIdlePeriodsTool()],
    llm=_llm,
    verbose=False,
)

report_generator = Agent(
    role="Productivity Report Generator",
    goal="Synthesize all specialist findings into a clear, actionable daily productivity report.",
    backstory=(
        "You are a productivity coach who writes concise, data-driven daily reviews. "
        "Your recommendations are always specific, prioritized, and immediately actionable."
    ),
    llm=_llm,
    verbose=False,
)
