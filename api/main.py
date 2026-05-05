
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Depends, HTTPException
from api.schemas import UserQueryRequest, AgentResponse, IncidentRequest
from multi_agent.orchestrator import Orchestrator
from mcp_client import MCPClient
from auth import authenticate
from models import LogEntry, QueryResponse, NewLogRequest, Incident as IncidentModel
from typing import List, Optional

app = FastAPI(
    title="Agentic Support API",
    version="0.1.0",
    description="API layer on top of MCP + multi-agent system"
)

orchestrator = Orchestrator()
mcp_client = MCPClient()

# Mock data for testing
mock_logs = [
    LogEntry(id=1, timestamp="2024-01-15T10:30:00Z", service="auth", severity="ERROR", message="Failed login attempt for user john@example.com"),
    LogEntry(id=2, timestamp="2024-01-15T10:31:00Z", service="auth", severity="ERROR", message="Invalid credentials provided"),
    LogEntry(id=3, timestamp="2024-01-15T10:32:00Z", service="auth", severity="WARN", message="Multiple failed login attempts detected"),
    LogEntry(id=4, timestamp="2024-01-15T10:33:00Z", service="banking", severity="INFO", message="Account balance inquiry successful"),
    LogEntry(id=5, timestamp="2024-01-15T10:34:00Z", service="auth", severity="ERROR", message="Account locked due to suspicious activity"),
]

mock_incidents = []

# ----------------------------

# ----------------------------
# Health check
# ----------------------------
@app.get("/health")
def health():
    return {"status": "ok"}

# ----------------------------
# MCP Server Endpoints (for testing)
# ----------------------------
@app.get("/logs", response_model=QueryResponse, dependencies=[Depends(authenticate)])
def get_logs(service: Optional[str] = None, severity: Optional[str] = None):
    """Get all logs with optional filtering."""
    filtered_logs = mock_logs
    
    if service:
        filtered_logs = [log for log in filtered_logs if log.service == service]
    if severity:
        filtered_logs = [log for log in filtered_logs if log.severity == severity]
    
    return QueryResponse(logs=filtered_logs, count=len(filtered_logs))

@app.get("/logs/{log_id}", response_model=LogEntry, dependencies=[Depends(authenticate)])
def get_log_by_id(log_id: int):
    """Get a specific log by ID."""
    for log in mock_logs:
        if log.id == log_id:
            return log
    raise HTTPException(status_code=404, detail="Log not found")

@app.post("/logs", response_model=LogEntry, dependencies=[Depends(authenticate)])
def create_log(payload: NewLogRequest):
    """Create a new log entry."""
    new_id = max(log.id for log in mock_logs) + 1 if mock_logs else 1
    new_log = LogEntry(
        id=new_id,
        timestamp="2024-01-15T12:00:00Z",  # Current timestamp
        service=payload.service,
        severity=payload.severity,
        message=payload.message
    )
    mock_logs.append(new_log)
    return new_log

@app.get("/incidents", dependencies=[Depends(authenticate)])
def get_incidents():
    """Get all incidents."""
    return mock_incidents

@app.post("/incidents", dependencies=[Depends(authenticate)])
def create_incident_endpoint(payload: IncidentRequest):
    """Create a new incident."""
    new_id = len(mock_incidents) + 1
    new_incident = IncidentModel(
        id=new_id,
        category=payload.category,
        description=payload.description,
        customer_id=payload.customer_id,
        status="open"
    )
    mock_incidents.append(new_incident)
    return new_incident

# ----------------------------
# User Query Endpoint
# ----------------------------
@app.post(
    "/support/query",
    response_model=AgentResponse,
    dependencies=[Depends(authenticate)]
)
def handle_query(payload: UserQueryRequest):
    """
    Entry point for user questions.
    Delegates to multi-agent system.
    """
    response = orchestrator.handle_user_query(payload.query)

    return AgentResponse(
        summary=response["summary"],
        recommendation=response["recommendation"],
        confidence=response["confidence"],
        related_logs=response["related_logs"]
    )

# ----------------------------
# Incident Creation Endpoint
# ----------------------------
@app.post(
    "/support/incidents",
    dependencies=[Depends(authenticate)]
)
def create_incident(payload: IncidentRequest):
    """
    Creates an incident via MCP server.
    """
    return mcp_client.create_incident(
        category=payload.category,
        description=payload.description,
        customer_id=payload.customer_id
    )