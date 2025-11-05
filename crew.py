from crewai import Crew, Task
from agents.email_reader_agent import email_reader_agent
from agents.summarizer_agent import summarizer_agent
from agents.categorizer_agent import categorizer_agent
from agents.priority_manager_agent import priority_manager_agent
from agents.auto_responder_agent import auto_responder_agent
from agents.scheduler_agent import scheduler_agent
from utils.user_preferences import UserPreferences
from utils.email_security import EmailSecurityChecker

from utils.gmail_utils import (
    fetch_unread_emails, 
    send_email_reply, 
    mark_as_read_and_label,
    mark_as_read
)
from utils.groq_utils import (
    groq_summarize, 
    groq_generate_reply, 
    groq_categorize,
    groq_get_priority_score,
    groq_check_scheduling
)
from utils.email_security import EmailSecurityChecker
from utils.auto_reply_manager import AutoReplyManager

# Workflow function to orchestrate all task-agent steps
def run_email_automation(preferences=None, max_emails=5):
    if preferences is None:
        preferences = UserPreferences()
    
    print("\n🔄 Starting Agentic Email Automation with User Preferences...\n")

    # Initialize security checker
    email_security = EmailSecurityChecker()

    # Create the crew
    email_crew = Crew(
        agents=[
            email_reader_agent,
            summarizer_agent,
            categorizer_agent,
            priority_manager_agent,
            auto_responder_agent,
            scheduler_agent
        ],
        tasks=[],
        verbose=True
    )

    # === Step 1: Fetch Unread Emails using Email Reader Agent ===
    print(f"📥 Fetching up to {max_emails} unread emails...")
    emails = fetch_unread_emails(max_emails=max_emails)
    if not emails:
        return "✅ Inbox is clean! No unread emails."

    # === Step 2: Process Emails with Agents ===
    emails_processed = 0
    auto_replied = 0
    scheduled_events = []

    emails_processed = 0
    auto_replied = 0
    scheduled_events = []
    
    for email in emails:
        try:
            print(f"\n📧 Processing email from: {email['from']}")
            
            # Security check first
            security_check = email_security.check_email_security(email)
            if not security_check['is_safe']:
                print(f"🚫 Email failed security check: {', '.join(security_check['warnings'])}")
                email["summary"] = "Email blocked due to security concerns"
                email["category"] = "BLOCKED"
                email["priority"] = 0
                email["schedule_info"] = None
                emails_processed += 1
                # Mark blocked emails as read too
                mark_as_read(email['service'], email['id'])
                continue
            
            # Summarization Task
            summarize_task = Task(
                description=f"Summarize this email:\n\nFrom: {email['from']}\nSubject: {email['subject']}\n\n{email['body']}",
                expected_output="A concise 2-3 sentence summary of the email.",
                agent=summarizer_agent
            )
            email["summary"] = groq_summarize(email["body"])
            print(f"📋 Summary: {email['summary']}")
            
            # Categorization Task
            categorize_task = Task(
                description=f"Categorize this email:\n\nFrom: {email['from']}\nSubject: {email['subject']}\nSummary: {email['summary']}",
                expected_output="Email category (URGENT/WORK/PERSONAL/PROMOTION/SPAM)",
                agent=categorizer_agent
            )
            email["category"] = groq_categorize(email["body"], email["from"])
            print(f"📑 Category: {email['category']}")
            
            # Update Gmail labels and mark as read
            mark_as_read_and_label(email["id"], email["category"])
            
            # Priority Scoring Task
            priority_task = Task(
                description=f"Rate priority for this email:\n\nCategory: {email['category']}\nFrom: {email['from']}\nSubject: {email['subject']}\nSummary: {email['summary']}",
                expected_output="Priority score (1-5)",
                agent=priority_manager_agent
            )
            email["priority"] = groq_get_priority_score(email["category"], email["body"])
            print(f"⭐ Priority: {'⭐' * email['priority']} ({email['priority']}/5)")
            
            # Schedule Detection Task
            schedule_task = Task(
                description=f"Check for scheduling needs:\n\nFrom: {email['from']}\nSubject: {email['subject']}\nBody: {email['body']}",
                expected_output="Meeting/schedule details if found",
                agent=scheduler_agent
            )
            schedule_info = groq_check_scheduling(email["body"])
            if schedule_info != "NO_SCHEDULE":
                print(f"📅 Schedule found:\n{schedule_info}")
                email["schedule_info"] = schedule_info
            else:
                email["schedule_info"] = None
            
            # Mark the email as read after successful processing
            mark_as_read(email['service'], email['id'])
            
            emails_processed += 1
            
        except Exception as e:
            print(f"❌ Error processing email: {str(e)}")
            continue

    # Sort emails by priority
    sorted_emails = sorted(emails, key=lambda x: x["priority"], reverse=True)

    # Generate draft replies only for important emails
    print("\n✉️ Generating draft replies for high-priority emails...")
    auto_replies = []
    for email in sorted_emails:
        # Only generate replies for URGENT or high-priority WORK emails
        if (email["category"] == "URGENT" or 
            (email["category"] == "WORK" and email["priority"] >= 4) and
            not any(x in email["from"].lower() for x in ["no-reply", "noreply", "donotreply"])):
            
            reply_task = Task(
                description=f"Generate reply for:\n\nFrom: {email['from']}\nSubject: {email['subject']}\nSummary: {email['summary']}\nCategory: {email['category']}",
                expected_output="Professional email reply",
                agent=auto_responder_agent
            )
            reply = groq_generate_reply(email["body"], email["from"], email["subject"])
            print(f"\n📧 Draft reply for: {email['from']}")
            print(f"📋 Subject: Re: {email['subject']}")
            print(f"📑 Category: {email['category']}")
            print(f"⭐ Priority: {email['priority']}/5")
            print("\n💬 Suggested reply:\n-------------------")
            print(reply)
            print("-------------------")
            auto_replies.append((email["id"], reply))
        
    print("\n✅ Workflow complete.")

    # Return both a summary and the detailed processed emails so callers (like the API)
    # can render the full list in the frontend.
    return {
        "emails_processed": len(emails),
        "auto_replied": len(auto_replies),
        "scheduled_events": [
            {
                "summary": email["summary"],
                "from": email["from"],
                "schedule_info": email["schedule_info"]
            }
            for email in emails
            if email.get("schedule_info")
        ],
        "emails": emails,
        "auto_replies": auto_replies,
    }
