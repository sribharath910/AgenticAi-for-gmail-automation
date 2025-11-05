from crewai import Agent

categorizer_agent = Agent(
    role="Email Categorizer",
    goal="Tag emails by category such as Work, Personal, Promotion, or Urgent",
    backstory=(
        "You're an expert in email classification. Based on content and sender, you assign the email into predefined categories "
        "to help prioritize and filter them."
    ),
    verbose=True,
    allow_delegation=False
)
