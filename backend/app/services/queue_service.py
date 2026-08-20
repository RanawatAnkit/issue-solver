import redis
import json
from app.config import settings

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

def push_job(agent_run_id: int, installation_id: int):
    job = {
        "agent_run_id": agent_run_id,
        "installation_id": installation_id
    }
    redis_client.lpush("issue_queue", json.dumps(job))
