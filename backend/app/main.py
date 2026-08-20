from fastapi import FastAPI
from app.api import health, webhooks, issues, agent_runs

app = FastAPI(title="Auto Issue Solver (25% Milestone)")

app.include_router(health.router)
app.include_router(webhooks.router)
app.include_router(issues.router)
app.include_router(agent_runs.router)
