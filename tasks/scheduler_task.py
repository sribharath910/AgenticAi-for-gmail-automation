from crewai import Task
from agents.scheduler_agent import scheduler_agent

scheduler_task = Task(
    description="Identify meetings or follow-up requests in emails and schedule them using Google Calendar API.",
    expected_output="Events added to calendar and confirmation status.",
    agent=scheduler_agent
)
