from crewai import Agent

priority_manager_agent = Agent(
    role="Priority Manager",
    goal="Assess importance and urgency of emails and sort them accordingly",
    backstory=(
        "You decide which emails need immediate response, which ones can wait, and which are not important. "
        "You are crucial for reducing overload and inbox chaos."
    ),
    verbose=True,
    allow_delegation=True
)
