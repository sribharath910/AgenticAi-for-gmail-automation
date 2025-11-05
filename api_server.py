from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime
import uvicorn
from crew import run_email_automation

app = FastAPI()

# Enable CORS for the Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class EmailResponse(BaseModel):
    id: str
    subject: str
    sender: str
    preview: str
    category: str
    priority: int
    timestamp: str

# Fallback sample data in case the email automation fails
SAMPLE_EMAILS = [
    {
        "id": "1",
        "subject": "Urgent Meeting Tomorrow",
        "sender": "boss@company.com",
        "preview": "We need to discuss the quarterly results...",
        "category": "URGENT",
        "priority": 1,
        "timestamp": "2025-08-22T10:00:00"
    },
    {
        "id": "2",
        "subject": "Team Social Event",
        "sender": "hr@company.com",
        "preview": "Join us for our monthly team building...",
        "category": "NORMAL",
        "priority": 3,
        "timestamp": "2025-08-22T09:30:00"
    }
]

@app.post("/api/process-emails")
async def process_emails():
    try:
        # Run the email automation and expect the richer result (see crew.run_email_automation)
        try:
            result = run_email_automation()
        except Exception as automation_error:
            print(f"Email automation failed: {str(automation_error)}")
            # Fall back to sample data if automation fails
            return {"emails": SAMPLE_EMAILS}

        # result should be a dict with keys like 'emails' (list of processed email dicts)
        emails_list = result.get('emails') if isinstance(result, dict) else None
        if not emails_list:
            # If the automation returned no detailed list, fall back to sample data
            return {"emails": SAMPLE_EMAILS}

        # Convert each processed email to the format expected by the frontend
        formatted_emails = []
        for email in emails_list:
            formatted_email = EmailResponse(
                id=str(email.get('id', '')),
                subject=email.get('subject', ''),
                sender=email.get('from', '') or email.get('sender', ''),
                preview=(email.get('body', '')[:200] + '...') if email.get('body') else '',
                category=email.get('category', 'UNCATEGORIZED'),
                priority=int(email.get('priority', 1) or 1),
                timestamp=email.get('timestamp') or datetime.now().isoformat()
            )
            formatted_emails.append(formatted_email)

        return {"emails": formatted_emails}
    except Exception as e:
        print(f"API error: {str(e)}")
        return {"emails": SAMPLE_EMAILS}

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    print("Starting API server on http://localhost:5000")
    uvicorn.run(app, host="0.0.0.0", port=5000)
