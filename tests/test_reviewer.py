import os
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from click.testing import CliRunner

from llm_reviewer.config import Config
from llm_reviewer.models import ProjectReview, FileReview, CodeIssue
from llm_reviewer.git_utils import GitHelper
from llm_reviewer.cli import main

class TestConfig(unittest.TestCase):
    """Tests configuration initialization and validation."""

    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key", "OPENAI_MODEL": "gpt-4o", "REVIEW_FOCUS": "OOP,Security"})
    def test_config_loads_env(self):
        config = Config()
        self.assertEqual(config.api_key, "test-key")
        self.assertEqual(config.model, "gpt-4o")
        self.assertEqual(config.focus_areas, ["OOP", "Security"])

    @patch.dict(os.environ, {}, clear=True)
    def test_config_validation_raises(self):
        config = Config()
        config.api_key = None  # Ensure it is None
        with self.assertRaises(ValueError):
            config.validate()

class TestModels(unittest.TestCase):
    """Tests Pydantic validation schemas."""

    def test_code_issue_instantiation(self):
        issue = CodeIssue(
            file_path="main.py",
            start_line=10,
            end_line=15,
            severity="critical",
            category="OOP/SOLID",
            title="LSP Violation",
            description="Subtype changes parent contract.",
            suggestion="Refactor subclass methods."
        )
        self.assertEqual(issue.file_path, "main.py")
        self.assertEqual(issue.severity, "critical")

    def test_project_review_bounds(self):
        # Valid scores (1-10) should succeed
        review = ProjectReview(
            overall_score=8,
            summary="Great architecture",
            file_reviews=[]
        )
        self.assertEqual(review.overall_score, 8)

        # Invalid score > 10 should raise ValueError
        with self.assertRaises(ValueError):
            ProjectReview(
                overall_score=12,
                summary="Invalid score",
                file_reviews=[]
            )

class TestGitHelper(unittest.TestCase):
    """Tests Git utilities."""

    @patch('subprocess.run')
    def test_is_git_repo_true(self, mock_run):
        mock_result = MagicMock()
        mock_result.stdout = "true"
        mock_result.returncode = 0
        mock_run.return_value = mock_result
        
        helper = GitHelper()
        self.assertTrue(helper.is_git_repo())

    @patch('subprocess.run')
    def test_is_git_repo_false(self, mock_run):
        mock_run.side_effect = FileNotFoundError()
        helper = GitHelper()
        self.assertFalse(helper.is_git_repo())

class TestCLI(unittest.TestCase):
    """Tests CLI endpoints using Click CliRunner."""

    def test_help_command(self):
        runner = CliRunner()
        result = runner.invoke(main, ["--help"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("LLM CLI Code Reviewer & Analyzer", result.output)

    def test_review_no_args_fails(self):
        runner = CliRunner()
        result = runner.invoke(main, ["review", "-k", "test-key"])
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Please specify a target to review", result.output)

    def test_review_conflicting_args_fails(self):
        runner = CliRunner()
        # Create temp files to make click.Path(exists=True) happy
        with runner.isolated_filesystem():
            Path("dummy.py").touch()
            result = runner.invoke(main, ["review", "-f", "dummy.py", "--git-diff", "-k", "test-key"])
            self.assertNotEqual(result.exit_code, 0)
            self.assertIn("Conflict in parameters", result.output)

if __name__ == "__main__":
    unittest.main()
