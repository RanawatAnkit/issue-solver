import hmac
import hashlib
import subprocess
import os
import shutil
import logging
from app.config import settings
from github import GithubIntegration

logger = logging.getLogger(__name__)

def verify_signature(payload: bytes, signature_header: str) -> bool:
    if not signature_header:
        return False
    hash_object = hmac.new(settings.GITHUB_WEBHOOK_SECRET.encode('utf-8'), msg=payload, digestmod=hashlib.sha256)
    expected_signature = "sha256=" + hash_object.hexdigest()
    return hmac.compare_digest(expected_signature, signature_header)

def get_installation_token(installation_id: int) -> str:
    try:
        with open(settings.GITHUB_APP_PRIVATE_KEY_PATH, 'r') as key_file:
            private_key = key_file.read()
        integration = GithubIntegration(str(settings.GITHUB_APP_ID), private_key)
        token = integration.get_access_token(installation_id)
        return token.token
    except Exception as e:
        logger.error(f"GitHub App authentication failed for installation {installation_id}: {e}")
        raise

def clone_repository(clone_url: str, token: str, temp_dir: str):
    if clone_url.startswith("https://"):
        auth_url = clone_url.replace("https://", f"https://x-access-token:{token}@")
    else:
        auth_url = clone_url
    
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
        
    result = subprocess.run(
        ["git", "clone", "--depth", "1", auth_url, temp_dir],
        check=False,
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        error_msg = result.stderr.strip()
        logger.error(f"Failed to clone repository {clone_url}. Return code: {result.returncode}, Stderr: {error_msg}")
        raise RuntimeError(f"Repository clone failed: {error_msg}")
