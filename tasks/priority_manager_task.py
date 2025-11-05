from crewai import Task
from agents.priority_manager_agent import priority_manager_agent

priority_manager_task = Task(
    description="Sort the emails by urgency and importance. Use metadata like sender, keywords, and category.",
    expected_output="An ordered list of emails ranked by priority level.",
    agent=priority_manager_agent
)
