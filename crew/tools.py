import base64
import json
from datetime import date
from pathlib import Path

from crewai.tools import BaseTool
from openai import OpenAI

from config.settings import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_VL_MODEL
from db import database as db

_client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
_TODAY  = date.today().isoformat()


class AnalyzeScreenshotsTool(BaseTool):
    name: str        = "analyze_screenshots"
    description: str = (
        "Sends today's screenshots to the vision model and returns a JSON list of "
        "{time, analysis} describing what the user was working on in each snapshot."
    )

    def _run(self) -> str:
        rows = db.fetchall(
            "SELECT id, filepath, timestamp FROM screenshots WHERE DATE(timestamp) = ? ORDER BY timestamp",
            (_TODAY,)
        )
        if not rows:
            return json.dumps([])

        results = []
        for row in rows:
            p = Path(row["filepath"])
            if not p.exists():
                continue

            img_b64 = base64.b64encode(p.read_bytes()).decode()
            resp    = _client.chat.completions.create(
                model=DEEPSEEK_VL_MODEL,
                max_tokens=120,
                messages=[{
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{img_b64}"}
                        },
                        {
                            "type": "text",
                            "text": (
                                "In 2 sentences: what task/app is the user working on? "
                                "Tag it as one of: coding, communication, browsing, media, other."
                            )
                        }
                    ]
                }]
            )
            analysis = resp.choices[0].message.content.strip()

            # Cache analysis back to DB so re-runs are free
            db.execute(
                "UPDATE screenshots SET analysis = ? WHERE id = ?",
                (analysis, row["id"])
            )
            results.append({"time": row["timestamp"], "analysis": analysis})

        return json.dumps(results)


class GetActivitySummaryTool(BaseTool):
    name: str        = "get_activity_summary"
    description: str = (
        "Returns today's aggregated app usage (time per app in seconds) "
        "and the total number of context switches."
    )

    def _run(self) -> str:
        app_usage = db.fetchall(
            """SELECT app_name, SUM(duration_seconds) AS total_seconds
               FROM activity_logs
               WHERE DATE(timestamp) = ?
               GROUP BY app_name
               ORDER BY total_seconds DESC""",
            (_TODAY,)
        )
        switch_count = db.fetchone(
            "SELECT COUNT(*) AS cnt FROM activity_logs WHERE DATE(timestamp) = ?",
            (_TODAY,)
        )
        return json.dumps({
            "app_usage": [dict(r) for r in app_usage],
            "context_switches": switch_count["cnt"] if switch_count else 0
        })


class GetIdlePeriodsTool(BaseTool):
    name: str        = "get_idle_periods"
    description: str = (
        "Returns today's idle/break periods with timestamps and their total cumulative duration."
    )

    def _run(self) -> str:
        periods = db.fetchall(
            """SELECT start_time, end_time, duration_seconds
               FROM idle_periods
               WHERE DATE(start_time) = ?
               ORDER BY start_time""",
            (_TODAY,)
        )
        total = db.fetchone(
            "SELECT SUM(duration_seconds) AS total FROM idle_periods WHERE DATE(start_time) = ?",
            (_TODAY,)
        )
        return json.dumps({
            "idle_periods":       [dict(r) for r in periods],
            "total_idle_seconds": total["total"] if total and total["total"] else 0
        })


class GetMoodLogsTool(BaseTool):
    name: str        = "get_mood_logs"
    description: str = "Returns today's energy check-in log as a list of {energy_level, timestamp}."

    def _run(self) -> str:
        rows = db.fetchall(
            "SELECT energy_level, timestamp FROM mood_logs WHERE DATE(timestamp) = ? ORDER BY timestamp",
            (_TODAY,)
        )
        return json.dumps([dict(r) for r in rows])
