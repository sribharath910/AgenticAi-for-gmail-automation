from crewai import Agent

summarizer_agent = Agent(
    role="Email Summarizer",
    goal="Summarize the content of each email concisely",
    backstory=(
        "You're a skilled NLP summarization assistant that uses Gemini to extract the key points from long emails. "
        "You produce TL;DR summaries that are short, accurate, and context-aware."
    ),
    verbose=True,
    allow_delegation=False
)
