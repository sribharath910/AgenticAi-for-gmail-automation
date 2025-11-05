from crewai import Task
from agents.summarizer_agent import summarizer_agent

summarizer_task = Task(
    description="Summarize each fetched email in two lines using Gemini.",
    expected_output="A list of TL;DR summaries for each email.",
    agent=summarizer_agent
)
