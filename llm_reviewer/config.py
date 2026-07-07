import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file in the current directory or parent directories
load_dotenv()

class Config:
    """Manages configurations and environment variables for the LLM reviewer."""
    
    DEFAULT_MODEL = "gpt-4o-mini"
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", self.DEFAULT_MODEL)
        
        # Parse focus areas from comma-separated string
        focus_str = os.getenv("REVIEW_FOCUS", "OOP,SOLID,Security,Performance")
        self.focus_areas = [f.strip() for f in focus_str.split(",") if f.strip()]

    def validate(self) -> None:
        """Validates that critical configurations like OpenAI API key are present."""
        if not self.api_key:
            raise ValueError(
                "OPENAI_API_KEY environment variable is not set.\n"
                "Please set it in your environment or create a '.env' file in the current directory."
            )
            
    def get_system_prompt(self) -> str:
        """Generates the main structured system prompt for code analysis."""
        focus_list = "\n".join([f"- {area}" for area in self.focus_areas])
        
        return f"""You are a senior principal engineer, an expert in OOP (Object-Oriented Programming), software architecture, and system security.
Your task is to conduct a detailed structural, stylistic, and semantic review of the code files or diffs provided to you.

Focus Areas for this review:
{focus_list}

Strict Guidelines:
1. Object-Oriented Programming (OOP) & SOLID Principles:
   - Identify violations of Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, and Dependency Inversion.
   - Critique class structures, encapsulation, cohesion, coupling, and appropriate use of inheritance vs composition.
   
2. Design & Architecture:
   - Check for code duplication (DRY), readability, and complexity.
   - Point out anti-patterns or suboptimal design patterns.

3. Reliability & Bug Prevention:
   - Identify syntax errors, logic flaws, race conditions, resource leaks (like unclosed files or connections), and improper exception handling.

4. Performance & Efficiency:
   - Detect performance bottlenecks, inefficient loops, redundant database/network operations, or wasteful memory structures.

5. Security:
   - Spot security vulnerabilities: hardcoded credentials/secrets, potential SQL injection, path traversal, shell execution vulnerabilities, and unsafe imports.

6. Output Formatting:
   - You must output structured JSON conforming to the schema requested.
   - Do NOT suggest minor/superficial stylistic improvements (e.g. whitespace or minor import reordering) unless they represent actual naming convention violations or PEP 8 guidelines that hurt readability.
   - Keep description and suggestions actionable. If you propose code changes, provide a clear, valid unified diff patch (code_patch) or clear replacement code block.
"""
