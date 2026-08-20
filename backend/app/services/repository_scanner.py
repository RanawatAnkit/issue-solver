import os
from typing import Dict, Any

IGNORED_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", "build", "dist"}

def scan_repository(repo_path: str) -> Dict[str, Any]:
    total_files = 0
    python_files = 0
    javascript_files = 0
    other_files = 0
    file_list = []
    
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        
        for file in files:
            total_files += 1
            rel_path = os.path.relpath(os.path.join(root, file), repo_path)
            # Ensure unified slash direction
            rel_path = rel_path.replace("\\", "/")
            file_list.append(rel_path)
            if file.endswith(".py"):
                python_files += 1
            elif file.endswith(".js") or file.endswith(".jsx"):
                javascript_files += 1
            else:
                other_files += 1
                
    return {
        "total_files": total_files,
        "python_files": python_files,
        "javascript_files": javascript_files,
        "other_files": other_files,
        "files": file_list
    }
