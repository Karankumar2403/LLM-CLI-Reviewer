from typing import Dict
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.syntax import Syntax
from rich.columns import Columns
from rich.rule import Rule
from llm_reviewer.models import ProjectReview, CodeIssue, FileReview

class ConsoleFormatter:
    """Handles formatting and rendering of review output to the command line using Rich."""
    
    def __init__(self):
        self.console = Console()

    def print_header(self) -> None:
        """Prints a beautiful CLI banner."""
        banner = """
 ╔═════════════════════════════════════════════════════════════╗
 ║              LLM CLI CODE REVIEWER & ANALYZER               ║
 ║      Enforcing OOP, SOLID Principles, and Security          ║
 ╚═════════════════════════════════════════════════════════════╝
        """
        self.console.print(Panel(Text(banner.strip(), style="bold cyan"), border_style="cyan"))

    def print_info(self, message: str) -> None:
        """Prints informational messages."""
        self.console.print(f"[blue]ℹ[/blue] {message}")

    def print_success(self, message: str) -> None:
        """Prints success messages."""
        self.console.print(f"[green]✔[/green] {message}")

    def print_error(self, message: str) -> None:
        """Prints error messages."""
        self.console.print(f"[red]✘ Error:[/red] {message}", style="bold red")

    def print_warning(self, message: str) -> None:
        """Prints warning messages."""
        self.console.print(f"[yellow]⚠ Warning:[/yellow] {message}")

    def _get_severity_style(self, severity: str) -> str:
        """Returns the appropriate Rich style for a given severity."""
        sev = severity.lower()
        if "critical" in sev:
            return "bold red"
        elif "warning" in sev:
            return "bold yellow"
        else:
            return "bold blue"

    def print_project_summary(self, review: ProjectReview) -> None:
        """Prints a summary panel of the complete project review."""
        score = review.overall_score
        
        # Color score based on value
        if score >= 8:
            score_color = "green"
        elif score >= 5:
            score_color = "yellow"
        else:
            score_color = "red"
            
        score_text = Text(f"Score: {score}/10", style=f"bold {score_color} size+2")
        
        summary_panel = Panel(
            Text(review.summary, style="white"),
            title=f"[bold]Project Review Summary[/bold]",
            subtitle=score_text,
            border_style="cyan",
            expand=False
        )
        self.console.print(summary_panel)
        self.console.print(Rule(style="dim cyan"))

    def print_file_reviews(self, review: ProjectReview) -> None:
        """Prints detail view for each file and its associated issues."""
        if not review.file_reviews:
            self.console.print("\n[green]No issues found. Excellent work![/green] 🎉")
            return

        total_issues = sum(len(f.issues) for f in review.file_reviews)
        if total_issues == 0:
            self.console.print("\n[green]No issues found in the reviewed files! Excellent code quality.[/green] 🎉")
            return

        for file_rev in review.file_reviews:
            if not file_rev.issues:
                continue
                
            self.console.print(f"\n[bold cyan]📄 File: {file_rev.file_path}[/bold cyan] (Score: {file_rev.score}/10)")
            self.console.print(f"[dim]{file_rev.summary}[/dim]")
            
            # Print issues table
            table = Table(show_header=True, header_style="bold magenta", box=None)
            table.add_column("Lines", width=8)
            table.add_column("Severity", width=12)
            table.add_column("Category", width=15)
            table.add_column("Issue Details")
            
            for issue in file_rev.issues:
                sev_style = self._get_severity_style(issue.severity)
                lines = f"{issue.start_line}-{issue.end_line}" if issue.start_line != issue.end_line else str(issue.start_line)
                
                table.add_row(
                    lines,
                    Text(issue.severity.upper(), style=sev_style),
                    issue.category,
                    Text(issue.title, style="bold white")
                )
                
            self.console.print(table)
            
            # Detailed expansion of each issue
            for idx, issue in enumerate(file_rev.issues, 1):
                self.console.print(Rule(style="dim grey"))
                sev_style = self._get_severity_style(issue.severity)
                
                header_text = Text()
                header_text.append(f"Issue #{idx}: ", style="bold")
                header_text.append(f"[{issue.severity.upper()}] ", style=sev_style)
                header_text.append(f"{issue.title} (Lines {issue.start_line}-{issue.end_line})", style="bold white")
                
                content = f"[bold]Category:[/bold] {issue.category}\n\n"
                content += f"[bold]Description:[/bold]\n{issue.description}\n\n"
                content += f"[bold]Suggestion:[/bold]\n{issue.suggestion}"
                
                self.console.print(Panel(
                    content,
                    title=header_text,
                    border_style="red" if "critical" in issue.severity.lower() else "yellow" if "warning" in issue.severity.lower() else "blue",
                    expand=False
                ))
                
                # Print code patch if available
                if issue.code_patch:
                    self.console.print("[bold green]Suggested Code Patch:[/bold green]")
                    # Use Syntax highlighter for python diffs or code snippets
                    syntax = Syntax(issue.code_patch.strip(), "python", theme="monokai", line_numbers=False)
                    self.console.print(Panel(syntax, border_style="green", expand=False))
                    
        self.console.print("\n")
