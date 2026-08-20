from pydantic import BaseModel
from typing import List

class IssueAnalysis(BaseModel):
    problem_summary: str
    expected_behavior: str
    current_behavior: str
    likely_affected_areas: List[str]

class PlannedFile(BaseModel):
    path: str
    reason: str
    planned_changes: List[str]

class SolutionPlan(BaseModel):
    summary: str
    likely_affected_files: List[PlannedFile]
    implementation_steps: List[str]
    risks: List[str]
    acceptance_criteria: List[str]
