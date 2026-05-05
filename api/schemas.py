from pydantic import BaseModel
from typing import Optional, List

class UserQueryRequest(BaseModel):
    query: str

class AgentResponse(BaseModel):
    summary: str
    recommendation: str
    confidence: float
    related_logs: List[int]

class IncidentRequest(BaseModel):
    category: str
    description: str
    customer_id: Optional[str] = None
