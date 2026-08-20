from fastapi import APIRouter, Request, Header, HTTPException, Depends
from sqlalchemy.orm import Session
import json
import logging
from app.db.session import get_db
from app.models.domain import Repository, Issue, AgentRun
from app.services.github_service import verify_signature
from app.services.queue_service import push_job

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

@router.post("/github")
async def github_webhook(
    request: Request,
    x_hub_signature_256: str = Header(None),
    db: Session = Depends(get_db)
):
    payload = await request.body()
    if not verify_signature(payload, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid signature")
        
    event = request.headers.get("x-github-event")
    if event != "issues":
        return {"status": "ignored", "reason": "Not an issues event"}
        
    data = json.loads(payload)
    action = data.get("action")
    if action not in ["opened", "reopened"]:
        return {"status": "ignored", "reason": f"Action {action} ignored"}
        
    repo_data = data["repository"]
    issue_data = data["issue"]
    installation_id = data.get("installation", {}).get("id")
    
    if not installation_id:
        logger.error("Missing installation ID in webhook payload. Event rejected.")
        raise HTTPException(status_code=400, detail="No installation ID found")
        
    logger.info(f"Webhook event received - Action: {action}, Repository: {repo_data.get('full_name')}, Issue: {issue_data.get('number')}, Installation ID: {installation_id}")

    # Upsert Repository
    repo = db.query(Repository).filter(Repository.github_id == repo_data["id"]).first()
    if not repo:
        repo = Repository(github_id=repo_data["id"])
        db.add(repo)
        
    repo.owner = repo_data["owner"]["login"]
    repo.name = repo_data["name"]
    repo.full_name = repo_data["full_name"]
    repo.clone_url = repo_data["clone_url"]
    
    db.commit()
    db.refresh(repo)
    
    # Upsert Issue
    issue = db.query(Issue).filter(Issue.github_issue_id == issue_data["id"]).first()
    if not issue:
        issue = Issue(github_issue_id=issue_data["id"], repository_id=repo.id)
        db.add(issue)
        
    issue.title = issue_data["title"]
    issue.body = issue_data["body"] or ""
    issue.state = issue_data["state"]
    issue.labels = [label["name"] for label in issue_data.get("labels", [])]
    
    db.commit()
    db.refresh(issue)
    
    # Create AgentRun
    agent_run = AgentRun(issue_id=issue.id)
    db.add(agent_run)
    db.commit()
    db.refresh(agent_run)
    
    # Push to queue
    push_job(agent_run.id, installation_id)
    
    return {"status": "accepted"}
