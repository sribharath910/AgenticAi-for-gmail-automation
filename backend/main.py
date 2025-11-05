import sys
import pathlib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from datetime import datetime

from app.models import EmailResponse
from app.email_processor import process_emails_with_ai
from app import storage
from pydantic import BaseModel
from typing import Optional

# Ensure project root is on sys.path so imports from utils/ resolve when running with app-dir
ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class DraftRequest(BaseModel):
    body: Optional[str] = None


class ScheduleRequest(BaseModel):
    scheduled_at: str

app = FastAPI(
    title="Email Assistant API",
    description="Backend API for the AI-powered Email Assistant",
    version="1.0.0"
)

# Enable CORS for the Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/process-emails")
async def process_emails():
    """
    Process emails using AI and return categorized results
    """
    try:
        emails = await process_emails_with_ai()
        # persist already handled by processor, but ensure it's saved
        storage.save_emails(emails)
        return {"emails": emails}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.get("/api/emails")
async def get_emails():
    """Return persisted emails"""
    emails = storage.load_emails()
    return {"emails": emails}


@app.post("/api/email/{email_id}/archive")
async def archive_email(email_id: str):
    emails = storage.load_emails()
    for e in emails:
        if e.get('id') == email_id:
            # Try to update on Gmail as well (best-effort)
            try:
                from utils import gmail_utils
                svc = gmail_utils.get_gmail_service()
                # mark as read and add ARCHIVED label via helper
                gmail_utils.mark_as_read_and_label(email_id, 'ARCHIVED')
            except Exception as ex:
                # log but continue
                print(f"Warning: could not update Gmail for archive: {ex}")
            e['category'] = 'ARCHIVED'
            storage.save_emails(emails)
            return {"email": e}
    raise HTTPException(status_code=404, detail="Email not found")


@app.post("/api/email/{email_id}/draft")
async def create_draft(email_id: str, payload: DraftRequest):
    emails = storage.load_emails()
    for e in emails:
        if e.get('id') == email_id:
            body = payload.body or f"Draft generated for: {e.get('subject')}"
            # create Gmail draft (best-effort)
            try:
                from utils import gmail_utils
                draft = gmail_utils.create_draft_for_reply(email_id, body)
                e['draft'] = {"body": body, "created_at": datetime.now().isoformat(), "remote": draft}
            except Exception as ex:
                print(f"Warning: could not create Gmail draft: {ex}")
                e['draft'] = {"body": body, "created_at": datetime.now().isoformat()}
            storage.save_emails(emails)
            return {"email": e}
    raise HTTPException(status_code=404, detail="Email not found")


@app.post("/api/email/{email_id}/schedule")
async def schedule_email(email_id: str, payload: ScheduleRequest):
    emails = storage.load_emails()
    for e in emails:
        if e.get('id') == email_id:
            e['scheduled'] = payload.scheduled_at
            e['category'] = 'SCHEDULED'
            storage.save_emails(emails)
            return {"email": e}
    raise HTTPException(status_code=404, detail="Email not found")

if __name__ == "__main__":
    import uvicorn
    print("Starting Email Assistant API on http://localhost:5001")
    uvicorn.run(app, host="0.0.0.0", port=5001)
