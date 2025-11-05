from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any


class EmailResponse(BaseModel):
    """
    Schema for email response sent to frontend
    """
    id: str
    subject: str
    sender: str
    preview: str
    category: str
    priority: int
    timestamp: str
    # optional fields that may be added by actions/AI
    summary: Optional[str] = None
    scheduled: Optional[str] = None
    draft: Optional[Dict[str, Any]] = None
    # auto-reply suggestions and metadata
    auto_reply_possible: Optional[bool] = None
    suggested_reply: Optional[str] = None
