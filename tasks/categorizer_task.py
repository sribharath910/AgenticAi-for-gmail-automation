from crewai import Task
from agents.categorizer_agent import categorizer_agent

categorizer_task = Task(
    description="Categorize each email as Work, Personal, Promotion, Spam, or Urgent based on its content and sender.",
    expected_output="A labeled list of categorized emails.",
    agent=categorizer_agent
)
