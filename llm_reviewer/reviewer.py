import os
from pathlib import Path
from typing import Dict, List, Set, Optional

from llm_reviewer.config import Config
from llm_reviewer.formatter import ConsoleFormatter
from llm_reviewer.llm import OpenAIReviewerClient
from llm_reviewer.git_utils import GitHelper

class CodeReviewer:
    """Orchestrates file reading, git differential reviews, OpenAI interaction, and output presentation."""
    
    SUPPORTED_EXTENSIONS: Set[str] = {
        '.py', '.js', '.jsx', '.ts', '.tsx', '.go', '.rs', 
        '.java', '.cpp', '.hpp', '.c', '.h', '.cs', '.rb', 
        '.php', '.pyw', '.html', '.css'
    }
    
    IGNORE_DIRS: Set[str] = {
        '.git', '.github', '.venv', 'venv', 'env', 'node_modules', 
        '__pycache__', 'build', 'dist', '.pytest_cache', '.idea', '.vscode'
    }

    def __init__(self, config: Config, formatter: ConsoleFormatter):
        self.config = config
        self.formatter = formatter
        self.llm_client = OpenAIReviewerClient(config)
        self.git_helper = GitHelper()

    def _is_supported_file(self, file_path: Path) -> bool:
        """Determines if a file is supported based on extension."""
        return file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS

    def _should_ignore_dir(self, dir_name: str) -> bool:
        """Determines if a directory should be ignored."""
        return dir_name in self.IGNORE_DIRS

    def _read_file_content(self, file_path: Path) -> Optional[str]:
        """Reads file content safely, returning None if reading fails or file is binary."""
        try:
            # Check file size to avoid processing massive files (e.g. > 500KB)
            if file_path.stat().st_size > 500 * 1024:
                self.formatter.print_warning(f"Skipping {file_path.name} (file too large > 500KB)")
                return None
                
            return file_path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            self.formatter.print_warning(f"Could not read {file_path}: {e}")
            return None

    def review_single_file(self, file_path: Path) -> None:
        """Performs a review on a single specified file."""
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
            
        if not self._is_supported_file(file_path):
            self.formatter.print_warning(f"File extension '{file_path.suffix}' might not be officially supported, continuing anyway.")

        self.formatter.print_info(f"Reading file: {file_path.name}...")
        content = self._read_file_content(file_path)
        if not content:
            self.formatter.print_error(f"Cannot read file or empty content: {file_path}")
            return

        self.formatter.print_info("Analyzing code structure and OOP design with OpenAI...")
        
        # Structure payload for review_files
        relative_path = file_path.name
        files_payload = {relative_path: content}
        
        project_review = self.llm_client.review_files(files_payload)
        
        # Render response
        self.formatter.print_success("Review complete!")
        self.formatter.print_project_summary(project_review)
        self.formatter.print_file_reviews(project_review)

    def review_directory(self, dir_path: Path) -> None:
        """Performs recursive directory-wide code review."""
        if not dir_path.exists() or not dir_path.is_dir():
            raise FileNotFoundError(f"Directory not found: {dir_path}")

        self.formatter.print_info(f"Scanning directory: {dir_path.resolve()}...")
        
        files_payload: Dict[str, str] = {}
        total_size = 0
        
        for root, dirs, files in os.walk(dir_path):
            # Prune ignored directories in-place
            dirs[:] = [d for d in dirs if not self._should_ignore_dir(d)]
            
            for file in files:
                full_path = Path(root) / file
                if self._is_supported_file(full_path):
                    content = self._read_file_content(full_path)
                    if content:
                        relative_path = str(full_path.relative_to(dir_path))
                        files_payload[relative_path] = content
                        total_size += len(content)

        if not files_payload:
            self.formatter.print_warning("No supported code files found in the specified directory.")
            return

        # Warn if workspace is exceptionally large for standard API context
        if total_size > 150000:
            self.formatter.print_warning(
                f"Directory contains {len(files_payload)} files (~{total_size // 1024} KB). "
                "This might take longer to process and approach context limits."
            )

        self.formatter.print_info(f"Analyzing {len(files_payload)} files with OpenAI...")
        project_review = self.llm_client.review_files(files_payload)
        
        # Render response
        self.formatter.print_success("Review complete!")
        self.formatter.print_project_summary(project_review)
        self.formatter.print_file_reviews(project_review)

    def review_git_changes(self, staged_only: bool = False) -> None:
        """Performs diff-based analysis on staged/unstaged changes."""
        self.formatter.print_info("Analyzing git repository status...")
        
        if not self.git_helper.is_git_repo():
            raise RuntimeError("Current directory is not a Git repository. Cannot perform differential review.")

        # 1. Retrieve changed files
        try:
            changed_files = self.git_helper.get_changed_files(staged_only=staged_only)
        except Exception as e:
            raise RuntimeError(f"Failed to query changed files: {e}")

        if not changed_files:
            mode_str = "staged " if staged_only else ""
            self.formatter.print_success(f"No {mode_str}changes detected in git repository. Nothing to review!")
            return

        self.formatter.print_info(f"Detected {len(changed_files)} changed files. Retrieving git diffs...")
        
        # 2. Retrieve diff
        try:
            diff = self.git_helper.get_diff(staged_only=staged_only)
        except Exception as e:
            raise RuntimeError(f"Failed to query git diff: {e}")

        # 3. Retrieve full file content for changed files to provide complete context
        files_context: Dict[str, str] = {}
        for file in changed_files:
            file_path = self.git_helper.repo_path / file
            if file_path.exists() and self._is_supported_file(file_path):
                content = self._read_file_content(file_path)
                if content:
                    files_context[file] = content

        self.formatter.print_info("Analyzing git diff and context with OpenAI...")
        project_review = self.llm_client.review_diff(diff, files_context)

        # Render response
        self.formatter.print_success("Review complete!")
        self.formatter.print_project_summary(project_review)
        self.formatter.print_file_reviews(project_review)
