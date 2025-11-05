from crewai import Agent

scheduler_agent = Agent(
    role="Task Scheduler",
    goal="Schedule meetings or reminders using Google Calendar",
    backstory=(
        "You're a scheduling assistant responsible for parsing time/date references from emails and adding them to the user's calendar. "
        "You handle confirmations, reminders, and time slot detection."
    ),
    verbose=True,
    allow_delegation=True
)
