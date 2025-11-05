import os
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage

def get_groq_client():
    return ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        model_name=os.getenv("MODEL_NAME", "meta-llama/llama-4-scout-17b-16e-instruct")
    )

def groq_summarize(text):
    """
    Enhanced email summarization with key information extraction.
    """
    llm = get_groq_client()
    prompt = f"""Analyze and summarize this email with high precision:

Input Email:
{text}

Provide a structured analysis in the following format:
1. SUMMARY: (2-3 clear, concise sentences capturing the main points)
2. KEY POINTS: (bullet points of crucial information)
3. ACTION ITEMS: (if any, list required actions)
4. DEADLINES: (if any, list dates and deadlines)
5. PRIORITY INDICATORS: (words/phrases indicating urgency or importance)

Focus on:
- Essential information only
- Specific details, numbers, and dates
- Action items and requirements
- Time-sensitive elements
- Key decisions or requests

Maintain factual accuracy and include any critical details."""

    response = llm.invoke([HumanMessage(content=prompt)])
    return str(response.content)

def groq_generate_reply(text, sender, subject):
    llm = get_groq_client()
    prompt = f"Write a professional reply to this email as Sri Bharath.\n\n" \
            f"Context: You are Sri Bharath. Your replies should be:\n" \
            f"- Professional yet warm and personable\n" \
            f"- Clear and direct in addressing the email's points\n" \
            f"- Maintain a confident and friendly tone\n" \
            f"- End with an appropriate closing and your name\n\n" \
            f"Original Email:\n" \
            f"From: {sender}\n" \
            f"Subject: {subject}\n" \
            f"Content: {text}\n\n" \
            f"Guidelines for the reply:\n" \
            f"1. Start with a proper greeting using the sender's name\n" \
            f"2. Acknowledge their email/request specifically\n" \
            f"3. Address all key points clearly and concisely\n" \
            f"4. Add a personal touch where appropriate\n" \
            f"5. End with a professional closing\n" \
            f"6. Sign as 'Best regards,\nSri Bharath' or 'Thanks & Regards,\nSri Bharath'"
    response = llm.invoke([HumanMessage(content=prompt)])
    return str(response.content)

def groq_categorize(text, sender):
    llm = get_groq_client()
    prompt = f"Analyze and categorize this email into one of these categories: URGENT, WORK, PERSONAL, PROMOTION, or SPAM.\n\n" \
            f"Categorization Guidelines:\n" \
            f"1. URGENT:\n" \
            f"   - Time-sensitive matters requiring immediate attention\n" \
            f"   - Emergency situations or critical deadlines\n" \
            f"   - Important business decisions needed within 24 hours\n" \
            f"   - Messages from high-priority contacts or management\n\n" \
            f"2. WORK:\n" \
            f"   - Professional communications\n" \
            f"   - Project-related discussions\n" \
            f"   - Team collaboration\n" \
            f"   - Business updates and reports\n" \
            f"   - Work-related meetings and schedules\n\n" \
            f"3. PERSONAL:\n" \
            f"   - Family and friends communications\n" \
            f"   - Personal appointments\n" \
            f"   - Non-work related matters\n" \
            f"   - Personal finance or bills\n\n" \
            f"4. PROMOTION:\n" \
            f"   - Marketing emails\n" \
            f"   - Newsletters\n" \
            f"   - Sales and discounts\n" \
            f"   - Product announcements\n" \
            f"   - Non-critical updates from services\n\n" \
            f"5. SPAM/FRAUD (carefully check for these indicators):\n" \
            f"   - Unsolicited offers\n" \
            f"   - Unknown senders with suspicious requests\n" \
            f"   - Misspelled sender domains\n" \
            f"   - Requests for sensitive information\n" \
            f"   - Urgent money transfers\n" \
            f"   - Too-good-to-be-true offers\n" \
            f"   - Phishing attempts\n" \
            f"   - Suspicious attachments\n\n" \
            f"Email to analyze:\n" \
            f"From: {sender}\n" \
            f"Content: {text}\n\n" \
            f"Instructions:\n" \
            f"1. Analyze both sender and content carefully\n" \
            f"2. Check for spam/fraud indicators first\n" \
            f"3. If not spam, determine the most appropriate category\n" \
            f"4. Respond with ONLY the category name in caps\n\n" \
            f"Return ONLY the category name (URGENT/WORK/PERSONAL/PROMOTION/SPAM)."
    response = llm.invoke([HumanMessage(content=prompt)])
    return str(response.content).strip().upper()

def groq_get_priority_score(category, text):
    llm = get_groq_client()
    prompt = f"Determine the priority score of this email on a scale of 1-5.\n\n" \
            f"Category: {category}\n" \
            f"Content: {text}\n\n" \
            f"Priority Level Guidelines:\n" \
            f"5 (Highest):\n" \
            f"- URGENT category emails requiring immediate action\n" \
            f"- Critical business matters\n" \
            f"- Emergency situations\n" \
            f"- Direct messages from top management\n\n" \
            f"4 (High):\n" \
            f"- Important WORK category emails needing attention today\n" \
            f"- Time-sensitive but not emergency matters\n" \
            f"- Project deadlines\n" \
            f"- Client communications\n\n" \
            f"3 (Medium):\n" \
            f"- Regular WORK communications\n" \
            f"- Team updates\n" \
            f"- Non-urgent PERSONAL matters\n" \
            f"- Standard business correspondence\n\n" \
            f"2 (Low):\n" \
            f"- Non-time-sensitive PERSONAL emails\n" \
            f"- Newsletter type content\n" \
            f"- Regular updates\n" \
            f"- General information\n\n" \
            f"1 (Lowest):\n" \
            f"- PROMOTION category emails\n" \
            f"- Bulk mailings\n" \
            f"- Non-critical updates\n" \
            f"- Optional reading material\n\n" \
            f"Note: SPAM category should return 0\n\n" \
            f"Special Rules:\n" \
            f"- SPAM category = 0\n" \
            f"- URGENT category minimum = 4\n" \
            f"- PROMOTION category maximum = 2\n\n" \
            f"Please analyze the content and return only a number 0-5."
    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        return int(str(response.content).strip())
    except:
        return 1

def groq_check_scheduling(text):
    llm = get_groq_client()
    prompt = f"Analyze this email for meeting requests or scheduling content.\n\n" \
            f"Email Content:\n" \
            f"{text}\n\n" \
            f"If you find scheduling-related content, extract:\n" \
            f"1. TYPE: Type of meeting\n" \
            f"2. DATE_TIME: Suggested date and time\n" \
            f"3. DURATION: Meeting duration if mentioned\n" \
            f"4. PARTICIPANTS: List of participants\n" \
            f"5. PURPOSE: Meeting purpose/agenda\n\n" \
            f"Format the response as:\n" \
            f"- If no scheduling content: Return exactly 'NO_SCHEDULE'\n" \
            f"- If scheduling content found: Return details in 'KEY: value' format\n\n" \
            f"Example format if meeting found:\n" \
            f"TYPE: Weekly Team Sync\n" \
            f"DATE_TIME: Next Tuesday at 2 PM\n" \
            f"DURATION: 1 hour\n" \
            f"PARTICIPANTS: Team A members\n" \
            f"PURPOSE: Sprint planning"
    response = llm.invoke([HumanMessage(content=prompt)])
    return str(response.content)
