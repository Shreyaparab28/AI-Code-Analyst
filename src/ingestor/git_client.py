# src/ingestor/git_client.py
from pathlib import Path
import shutil
import subprocess
from typing import Optional
from git import Repo, GitCommandError

def file_sha(repo_path: str, file_path: str) -> Optional[str]:
    """Get the SHA hash of the file in the repo."""
    try:
        repo = Repo(repo_path)
        rel_path = Path(file_path).relative_to(repo_path)
        blob = (repo.head.commit.tree / str(rel_path))
        return blob.hexsha
    except Exception:
        return None

def _probe_default_branch(git_url: str) -> str:
    """
    Try to discover default branch quickly. Fallback: try 'main' then 'master'.
    """
    # Ask the remote for HEAD (no full clone)
    try:
        out = subprocess.check_output(
            ["git", "ls-remote", "--symref", git_url, "HEAD"],
            stderr=subprocess.STDOUT,
            text=True,
        )
        # Example first line: "ref: refs/heads/master  HEAD"
        for line in out.splitlines():
            if line.startswith("ref: ") and "HEAD" in line:
                ref = line.split()[1]  # refs/heads/<branch>
                return ref.split("/")[-1]
    except Exception:
        pass

    # Quick fallbacks
    for candidate in ("main", "master"):
        try:
            tmp = Path("data/_probe_clone")
            if tmp.exists():
                shutil.rmtree(tmp, ignore_errors=True)
            Repo.clone_from(git_url, tmp, branch=candidate, depth=1)
            shutil.rmtree(tmp, ignore_errors=True)
            return candidate
        except Exception:
            shutil.rmtree(tmp, ignore_errors=True)
            continue
    return "main"

def clone_or_pull(git_url: str, repo_id: int, branch: str | None) -> str:
    path = Path(f"data/repos/repo_{repo_id}")
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and (path / ".git").exists():
        # Pull latest
        repo = Repo(path)
        repo.remotes.origin.fetch()
        try:
            repo.git.pull("--ff-only")
        except GitCommandError:
            # Fall back to normal pull if fast-forward fails
            repo.remotes.origin.pull()
        return str(path)

    # Determine branch if missing or incorrect
    default_branch = branch or _probe_default_branch(git_url)
    try:
        Repo.clone_from(git_url, path, branch=default_branch, depth=1)
        return str(path)
    except GitCommandError as e:
        # If default guess failed, try the other common branch
        if "Remote branch main not found" in str(e):
            Repo.clone_from(git_url, path, branch="master", depth=1)
            return str(path)
        if "Remote branch master not found" in str(e):
            Repo.clone_from(git_url, path, branch="main", depth=1)
            return str(path)
        raise
