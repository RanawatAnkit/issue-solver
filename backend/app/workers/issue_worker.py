import os
import shutil
import tempfile
import json
import logging
import redis
import time
import stat
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.domain import AgentRun, AgentRunStatus, Repository, Issue
from app.services.github_service import clone_repository, get_installation_token
from app.services.repository_scanner import scan_repository
from app.agents.issue_analyzer import analyze_issue
from app.agents.planner import generate_plan
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def process_job(agent_run_id: int, installation_id: int):
    db: Session = SessionLocal()
    agent_run = db.query(AgentRun).filter(AgentRun.id == agent_run_id).first()
    if not agent_run:
        logger.error(f"AgentRun {agent_run_id} not found.")
        db.close()
        return

    issue = agent_run.issue
    repository = issue.repository
    temp_dir = tempfile.mkdtemp(prefix=f"repo_{repository.id}_")

    try:
        logger.info("CLONING_REPOSITORY")
        agent_run.status = AgentRunStatus.CLONING_REPOSITORY
        agent_run.current_step = "Cloning repository"
        db.commit()

        token = get_installation_token(installation_id)
        clone_repository(repository.clone_url, token, temp_dir)
        logger.info("Repository cloned")

        logger.info("SCANNING_REPOSITORY")
        agent_run.status = AgentRunStatus.SCANNING_REPOSITORY
        agent_run.current_step = "Scanning repository"
        db.commit()
        
        file_list = scan_repository(temp_dir)
        logger.info("Repository scan complete")

        logger.info("ANALYZING_ISSUE")
        agent_run.status = AgentRunStatus.ANALYZING_ISSUE
        agent_run.current_step = "Analyzing issue"
        db.commit()

        issue_analysis = analyze_issue(
            repo_name=repository.full_name,
            issue_title=issue.title,
            issue_body=issue.body,
            labels=issue.labels,
            file_list=file_list
        )
        agent_run.issue_analysis = issue_analysis.model_dump()
        db.commit()
        logger.info("Issue analysis complete")

        logger.info("PLANNING")
        agent_run.status = AgentRunStatus.PLANNING
        agent_run.current_step = "Generating solution plan"
        db.commit()

        solution_plan = generate_plan(
            repo_name=repository.full_name,
            issue_analysis=issue_analysis,
            file_list=file_list
        )
        agent_run.solution_plan = solution_plan.model_dump()
        
        logger.info("Solution plan generated")
        agent_run.status = AgentRunStatus.PLAN_READY
        agent_run.current_step = "Basic solution plan generated successfully"
        db.commit()
        logger.info("PLAN_READY")

    except Exception as e:
        logger.exception("Error processing job")
        agent_run.status = AgentRunStatus.FAILED
        agent_run.error_message = str(e)
        agent_run.current_step = "Worker failed"
        db.commit()
    finally:
        if os.path.exists(temp_dir):
            def handle_remove_readonly(func, path, exc):
                try:
                    os.chmod(path, stat.S_IWRITE)
                    func(path)
                except Exception as err:
                    logger.warning(f"Could not remove readonly file {path}: {err}")
            try:
                shutil.rmtree(temp_dir, onerror=handle_remove_readonly)
                logger.info("Temporary directory cleaned")
            except Exception as e:
                logger.warning(f"Failed to fully clean temporary directory {temp_dir}: {e}")
        db.close()

def run_worker():
    redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
    logger.info("Worker started")
    logger.info("Waiting for next job")
    while True:
        try:
            _, job_data = redis_client.brpop("issue_queue", timeout=0)
            job = json.loads(job_data)
            logger.info("Job received")
            process_job(job["agent_run_id"], job["installation_id"])
            logger.info("Waiting for next job")
        except Exception as e:
            logger.error(f"Worker iteration error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    run_worker()
