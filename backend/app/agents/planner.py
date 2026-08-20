from app.schemas.agent import SolutionPlan, IssueAnalysis
from app.services.llm_service import get_llm_response
from typing import Dict, Any

def generate_plan(repo_name: str, issue_analysis: IssueAnalysis, file_list: Dict[str, Any]) -> SolutionPlan:
    system_prompt = (
        "You are an expert AI software architect.\n"
        "Create a solution plan for the analyzed GitHub issue based on the provided file list.\n"
        "You should suggest a detailed plan containing files, reasons, and steps, but you will not modify files yourself.\n"
        "Return the output strictly in the requested JSON structure. "
        "Your JSON must exactly match the SolutionPlan schema with keys: summary, likely_affected_files, implementation_steps, risks, acceptance_criteria."
    )
    
    files_str = "\n".join(file_list.get("files", []))
    
    prompt = (
        f"Repository: {repo_name}\n"
        f"Available Files:\n{files_str}\n\n"
        f"Issue Analysis:\n{issue_analysis.model_dump_json(indent=2)}\n"
    )
    
    return get_llm_response(prompt, system_prompt, SolutionPlan)
