from crewai import Task
from agents.auto_responder_agent import auto_responder_agent

auto_responder_task = Task(
    description="Use Gemini to generate personalized, polite responses to the top 3 high-priority emails.",
    expected_output="A dictionary of {email_id: generated_response} ready for sending.",
    agent=auto_responder_agent
)
