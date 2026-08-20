from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.domain import AgentRun

router = APIRouter(prefix="/agent-runs", tags=["agent-runs"])

@router.get("/{agent_run_id}")
def get_agent_run(agent_run_id: int, db: Session = Depends(get_db)):
    agent_run = db.query(AgentRun).filter(AgentRun.id == agent_run_id).first()
    if not agent_run:
        raise HTTPException(status_code=404, detail="AgentRun not found")
    return {
        "id": agent_run.id,
        "status": agent_run.status.value,
        "current_step": agent_run.current_step,
        "issue_analysis": agent_run.issue_analysis,
        "solution_plan": agent_run.solution_plan,
        "error_message": agent_run.error_message
    }
