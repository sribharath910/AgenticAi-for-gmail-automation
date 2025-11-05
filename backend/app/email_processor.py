from typing import List
from datetime import datetime
from app.models import EmailResponse

# Fallback sample data for testing
SAMPLE_EMAILS = [
    {
        "id": "1",
        "subject": "Urgent Meeting Tomorrow",
        "sender": "boss@company.com",
        "preview": "We need to discuss the quarterly results and prepare for the board meeting...",
        "category": "URGENT",
        "priority": 1,
        "timestamp": "2025-08-22T10:00:00"
    },
    {
        "id": "2",
        "subject": "Team Social Event",
        "sender": "hr@company.com",
        "preview": "Join us for our monthly team building event next Friday. Food and drinks provided!",
        "category": "NORMAL",
        "priority": 3,
        "timestamp": "2025-08-22T09:30:00"
    },
    {
        "id": "3",
        "subject": "Project Deadline Update",
        "sender": "project-manager@company.com",
        "preview": "The client has requested to move up the deadline. Let's discuss the implications.",
        "category": "IMPORTANT",
        "priority": 2,
        "timestamp": "2025-08-22T08:45:00"
    },
    {
        "id": "4",
        "subject": "Weekly Team Meeting",
        "sender": "team-lead@company.com",
        "preview": "Our weekly sync is scheduled for tomorrow at 10 AM. Please prepare your updates.",
        "category": "SCHEDULED",
        "priority": 2,
        "timestamp": "2025-08-23T10:00:00"
    },
    {
        "id": "5",
        "subject": "Holiday Schedule",
        "sender": "hr@company.com",
        "preview": "Please submit your holiday requests for the upcoming month by next week.",
        "category": "NORMAL",
        "priority": 3,
        "timestamp": "2025-08-22T11:15:00"
    },
    {
        "id": "6",
        "subject": "System Maintenance",
        "sender": "it@company.com",
        "preview": "Scheduled maintenance this weekend. Please save your work and log out by Friday.",
        "category": "SCHEDULED",
        "priority": 2,
        "timestamp": "2025-08-24T02:00:00"
    }
]

from .storage import save_emails
from utils import gmail_utils
from utils import groq_utils
from utils.auto_reply_manager import AutoReplyManager
from email.utils import parsedate_to_datetime
from typing import Optional


async def process_emails_with_ai() -> List[dict]:
    """
    Process real Gmail unread emails using the Gmail helper and return categorized results.
    Falls back to SAMPLE_EMAILS on any error.
    """
    try:
        raw = []
        try:
            raw = gmail_utils.fetch_unread_emails(max_emails=25)
        except Exception as ex:
            print(f"Warning: failed to fetch from Gmail: {ex}")

        if not raw:
            # fallback
            emails = SAMPLE_EMAILS
            try:
                save_emails(emails)
            except Exception:
                pass
            return emails

        processed = []
        for m in raw:
            mid = m.get('id')
            subject = m.get('subject') or ''
            sender = m.get('sender') or ''
            body = m.get('body') or ''
            date_raw = m.get('timestamp')
            ts = None
            if date_raw:
                try:
                    dt = parsedate_to_datetime(date_raw)
                    ts = dt.isoformat()
                except Exception:
                    ts = date_raw
            else:
                ts = datetime.now().isoformat()

            text = (body or subject).strip()
            preview = text[:240]

            # Use LLM-powered analysis when available
            summary: Optional[str] = None
            suggested_reply: Optional[str] = None
            auto_reply_possible = False
            schedule_info: Optional[str] = None

            try:
                # Try to get a structured summary
                summary = groq_utils.groq_summarize(subject + "\n\n" + body)
            except Exception as ex:
                print(f"LLM summarize failed for {mid}: {ex}")

            try:
                llm_cat = groq_utils.groq_categorize(subject + "\n\n" + body, sender)
                if llm_cat:
                    category = llm_cat
            except Exception as ex:
                print(f"LLM categorize failed for {mid}: {ex}")

            try:
                score = groq_utils.groq_get_priority_score(category, subject + "\n\n" + body)
                # Map score to priority (1 highest -> 1)
                if isinstance(score, int):
                    priority = max(1, min(5, score))
            except Exception as ex:
                print(f"LLM priority failed for {mid}: {ex}")

            try:
                sched = groq_utils.groq_check_scheduling(subject + "\n\n" + body)
                if sched and 'NO_SCHEDULE' not in sched:
                    schedule_info = sched
                    category = 'SCHEDULED'
            except Exception as ex:
                print(f"LLM scheduling detection failed for {mid}: {ex}")

            # Auto-reply decision and suggested reply
            try:
                arm = AutoReplyManager()
                can_reply, info = arm.can_auto_reply({'from': sender, 'subject': subject, 'body': body})
                auto_reply_possible = can_reply
                if can_reply:
                    try:
                        suggested_reply = groq_utils.groq_generate_reply(body, sender, subject)
                    except Exception as ex:
                        print(f"LLM generate reply failed for {mid}: {ex}")
            except Exception as ex:
                print(f"AutoReplyManager failed for {mid}: {ex}")

            # Simple heuristic categorization (fallback)
            lower = (subject + " " + body).lower()
            if any(k in lower for k in ['urgent', 'asap', 'immediately']):
                category = 'URGENT'
                priority = 1
            elif any(k in lower for k in ['deadline', 'important', 'action required']):
                category = 'IMPORTANT'
                priority = 2
            elif any(k in lower for k in ['meeting', 'schedule', 'calend', 'invite']):
                category = 'SCHEDULED'
                priority = 2
            else:
                category = 'NORMAL'
                priority = 3

            # Best-effort: mark read and add labels in Gmail
            try:
                gmail_utils.mark_as_read_and_label(mid, category)
            except Exception as ex:
                print(f"Warning: could not label message {mid}: {ex}")

            processed.append({
                'id': mid,
                'subject': subject,
                'sender': sender,
                'preview': preview,
                'category': category,
                'priority': priority,
                'timestamp': ts,
                'summary': summary,
                'suggested_reply': suggested_reply,
                'auto_reply_possible': auto_reply_possible,
                'scheduled': schedule_info
            })

        try:
            save_emails(processed)
        except Exception:
            pass

        return processed
    except Exception as e:
        print(f"Error processing emails: {str(e)}")
        return SAMPLE_EMAILS
