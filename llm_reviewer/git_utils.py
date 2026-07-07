import subprocess
from pathlib import Path
from typing import List, Dict, Optional

class GitHelper:
    """Helper class to interact with Git repository and extract diffs."""
    
    def __init__(self, repo_path: Optional[Path] = None):
        self.repo_path = repo_path or Path.cwd()

    def _run_git(self, args: List[str]) -> str:
        """Executes a git command and returns its stdout."""
        try:
            result = subprocess.run(
                ["git"] + args,
                cwd=str(self.repo_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            # Re-raise standard git error if command fails
            raise RuntimeError(f"Git command failed: {' '.join(args)}\nError: {e.stderr.strip()}")
        except FileNotFoundError:
            raise RuntimeError("Git executable not found. Please ensure Git is installed and in your PATH.")

    def is_git_repo(self) -> bool:
        """Checks if the workspace is inside a valid git repository."""
        try:
            output = self._run_git(["rev-parse", "--is-inside-work-tree"])
            return output == "true"
        except Exception:
            return False

    def get_changed_files(self, staged_only: bool = False) -> List[str]:
        """Gets a list of file paths that have been modified."""
        if not self.is_git_repo():
            raise RuntimeError(f"Directory {self.repo_path} is not a Git repository.")
            
        args = ["diff", "--name-only"]
        if staged_only:
            args.append("--cached")
        else:
            # Includes both staged and unstaged changes relative to HEAD
            args.append("HEAD")
            
        stdout = self._run_git(args)
        if not stdout:
            return []
        return [line.strip() for line in stdout.splitlines() if line.strip()]

    def get_diff(self, file_path: Optional[str] = None, staged_only: bool = False) -> str:
        """Retrieves the git diff for a specific file or the entire repository."""
        if not self.is_git_repo():
            raise RuntimeError(f"Directory {self.repo_path} is not a Git repository.")

        args = ["diff"]
        if staged_only:
            args.append("--cached")
        else:
            args.append("HEAD")

        if file_path:
            args.extend(["--", file_path])
            
        return self._run_git(args)

    def get_file_content_at_head(self, file_path: str) -> str:
        """Retrieves the file contents of a file at the HEAD commit."""
        try:
            return self._run_git(["show", f"HEAD:{file_path}"])
        except Exception:
            return ""
            
    def get_file_content_current(self, file_path: str) -> str:
        """Reads the current file content from the filesystem."""
        full_path = self.repo_path / file_path
        if full_path.exists():
            return full_path.read_text(encoding="utf-8", errors="replace")
        return ""
