import os
import sys
import click
from pathlib import Path
from typing import Optional

from llm_reviewer.config import Config
from llm_reviewer.formatter import ConsoleFormatter
from llm_reviewer.reviewer import CodeReviewer

@click.group()
@click.version_option(version="0.1.0")
def main():
    """LLM CLI Code Reviewer & Analyzer."""
    pass

@main.command()
@click.option("-f", "--file", type=click.Path(exists=True, dir_okay=False), help="Review a specific code file.")
@click.option("-d", "--dir", type=click.Path(exists=True, file_okay=False), help="Review all files in a directory recursively.")
@click.option("--git-diff", is_flag=True, help="Review uncommitted changes (staged and unstaged) relative to HEAD.")
@click.option("--git-staged", is_flag=True, help="Review only staged (cached) changes.")
@click.option("-m", "--model", type=str, help="Override OpenAI model (e.g. gpt-4o, gpt-4o-mini).")
@click.option("-k", "--api-key", type=str, help="Override OpenAI API Key.")
def review(
    file: Optional[str],
    dir: Optional[str],
    git_diff: bool,
    git_staged: bool,
    model: Optional[str],
    api_key: Optional[str]
):
    """Perform structural code analysis and review."""
    formatter = ConsoleFormatter()
    formatter.print_header()
    
    # 1. Setup configuration
    try:
        config = Config()
        if api_key:
            config.api_key = api_key
        if model:
            config.model = model
            
        # Ensure we have the api key
        config.validate()
    except Exception as e:
        formatter.print_error(str(e))
        sys.exit(1)

    # 2. Check options validity
    # Can only select one target mode
    target_count = sum([bool(file), bool(dir), bool(git_diff), bool(git_staged)])
    if target_count == 0:
        formatter.print_error(
            "Please specify a target to review.\n"
            "Use -f/--file, -d/--dir, --git-diff, or --git-staged.\n"
            "Run 'llm-review review --help' for more details."
        )
        sys.exit(1)
    elif target_count > 1:
        formatter.print_error(
            "Conflict in parameters. Please choose only ONE target category:\n"
            "either a file, a directory, --git-diff, or --git-staged."
        )
        sys.exit(1)

    # 3. Perform analysis
    reviewer = CodeReviewer(config, formatter)
    
    try:
        if file:
            reviewer.review_single_file(Path(file))
        elif dir:
            reviewer.review_directory(Path(dir))
        elif git_diff:
            reviewer.review_git_changes(staged_only=False)
        elif git_staged:
            reviewer.review_git_changes(staged_only=True)
    except Exception as e:
        formatter.print_error(f"Review failed: {e}")
        sys.exit(1)

@main.command()
def show_config():
    """Display current active configuration settings."""
    formatter = ConsoleFormatter()
    config = Config()
    
    click.echo("--- Current Configuration ---")
    click.echo(f"OpenAI API Key: {'Loaded (********)' if config.api_key else 'Not Set'}")
    click.echo(f"Active Model:   {config.model}")
    click.echo(f"Focus Areas:    {', '.join(config.focus_areas)}")
    
    # Check git presence
    from llm_reviewer.git_utils import GitHelper
    git = GitHelper()
    click.echo(f"Inside Git Repo: {git.is_git_repo()}")
    if git.is_git_repo():
        click.echo(f"Git Root Path:   {git.repo_path}")

if __name__ == "__main__":
    main()
