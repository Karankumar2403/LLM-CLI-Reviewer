from typing import List, Optional
from pydantic import BaseModel, Field

class CodeIssue(BaseModel):
    """Represents a specific code issue found during analysis."""
    file_path: str = Field(description="Relative path of the file containing the issue")
    start_line: int = Field(description="First line number of the issue (1-indexed)")
    end_line: int = Field(description="Last line number of the issue (1-indexed)")
    severity: str = Field(
        description="Severity of the issue: 'critical', 'warning', or 'suggestion'"
    )
    category: str = Field(
        description="Category of the issue: 'OOP/SOLID', 'Security', 'Bug/Reliability', 'Performance', 'Style/Readability'"
    )
    title: str = Field(description="Short descriptive title of the issue")
    description: str = Field(description="Explanation of the issue, stating why it is suboptimal or incorrect")
    suggestion: str = Field(description="Actionable instruction on how to resolve the issue")
    code_patch: Optional[str] = Field(
        default=None,
        description="Unified diff or replacement code snippet showing the fix. Leave empty if code changes are not applicable."
    )

class FileReview(BaseModel):
    """Represents the complete review of a single file."""
    file_path: str = Field(description="Path of the file analyzed")
    score: int = Field(
        description="Overall structural score of the file from 1 (poor) to 10 (excellent)",
        ge=1,
        le=10
    )
    summary: str = Field(description="High-level architectural summary of the file")
    issues: List[CodeIssue] = Field(description="List of issues identified in this file")

class ProjectReview(BaseModel):
    """Represents the overall consolidated project review."""
    overall_score: int = Field(
        description="Overall structural quality score from 1 (poor) to 10 (excellent)",
        ge=1,
        le=10
    )
    summary: str = Field(description="Consolidated high-level review of the checked codebase/diff")
    file_reviews: List[FileReview] = Field(description="Reviews for individual files")
