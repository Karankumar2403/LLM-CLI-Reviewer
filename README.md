# LLM-Powered CLI Code Reviewer

An intelligent, command-line interface (CLI) tool designed to perform structural code analysis, security scanning, and architectural audits on your codebase. Powered by the OpenAI API, it implements advanced prompt engineering, context engineering, and structured output schema validation to enforce verifiable software engineering standards and Object-Oriented Programming (OOP) fundamentals.

Unlike standard AI auto-completion, this tool acts as a senior principal engineer, critiquing OOP principles (SOLID, DRY), detecting security vulnerabilities (hardcoded credentials, injection vectors), preventing resource leaks, and suggesting refactoring modifications through clean visual diffs.

---

## 🌟 Key Features

- **Structural Code Analysis**: Reviews OOP structures, class design, cohesion, coupling, and SOLID principles.
- **Advanced Context Engineering**: Supplies full files or complete Git diffs alongside parent file contexts, ensuring the LLM understands surrounding software patterns rather than isolated code lines.
- **Validated Structured Outputs**: Guarantees JSON response schemas via OpenAI's Structured Outputs (`beta.chat.completions.parse`) validated by Pydantic models.
- **Flexible Targets**: Review single files, directories recursively, or Git differentials (unstaged & staged commits).
- **Interactive & Beautiful Interface**: Renders reviews, severity tables, and suggested refactoring patches dynamically using `rich` terminal output.

---

## 🛠️ Architecture and Stack

The reviewer is built in Python following clean OOP practices:

```
llm_reviewer/
  ├── cli.py         # Click command configurations and routing logic
  ├── config.py      # Configuration management (Dotenv integration and system prompts)
  ├── models.py      # Pydantic schemas validating AI outputs (ProjectReview, FileReview, CodeIssue)
  ├── llm.py         # OpenAI integration and structured prompt engineering
  ├── git_utils.py   # Shell-interfacing Git utilities for change extraction
  ├── formatter.py   # Premium console renderer utilizing rich panels and syntax highlighting
  └── reviewer.py    # Core orchestrator coordinating files, git, and LLM calls
```

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python**: `3.8+` (Tested on `3.12`)
- **Git**: Installed and in your system PATH (for git diff reviews)

### 2. Installation
Clone the repository and install it in editable mode:
```bash
git clone https://github.com/Karankumar2403/LLM-CLI-Reviewer.git
cd LLM-CLI-Reviewer
pip install -e .
```

This registers the command `llm-review` in your local command line environment.

### 3. Configuration
Create a `.env` file in the root of your project directory or copy the provided template:
```bash
cp .env.example .env
```

Configure your environment variables:
```ini
# Required: Your OpenAI API key
OPENAI_API_KEY=sk-...

# Optional: Default model (defaults to gpt-4o-mini)
OPENAI_MODEL=gpt-4o-mini

# Optional: Focus areas for the reviewer (comma-separated)
REVIEW_FOCUS=OOP,SOLID,Security,Performance
```

---

## 💻 Usage

Analyze your code by passing files, directories, or targeting active Git changes.

### 1. Review a Specific File
Analyze a single script for syntax, style, OOP structure, and vulnerabilities:
```bash
llm-review review --file path/to/my_class.py
```

### 2. Review a Directory Recursively
Scan all supported files (`.py`, `.js`, `.ts`, `.java`, etc.) inside a directory:
```bash
llm-review review --dir src/
```

### 3. Review Uncommitted Git Changes
Review all modifications in your repository (both staged and unstaged) relative to `HEAD`:
```bash
llm-review review --git-diff
```

### 4. Review Staged Git Changes Only
Perfect as a pre-commit check to ensure staged changes follow standards before committing:
```bash
llm-review review --git-staged
```

### 5. Override Parameters on the Fly
You can override the model or API key directly from the command line:
```bash
llm-review review --file app.py --model gpt-4o --api-key sk-custom_key...
```

---

## 🧠 Prompt & Output Engineering Details

To enforce verifiable software engineering standards and prevent hallucinated or unstructured outputs, the tool applies three layers of validation:

### A. Context-Rich System Prompts
The prompt configures the LLM into a specific persona (Senior Principal Engineer) and feeds it explicit, actionable checks covering:
1. **SOLID Principles**: (e.g., interface segregation, dependency inversion).
2. **Encapsulation & Cohesion**: (e.g., checking for leaked variables, tight coupling, and class hierarchy).
3. **Security Analysis**: (e.g., SQL injections, command injection, hardcoded tokens, unsafe modules).
4. **Reliability**: (e.g., unclosed file descriptors, thread safety, general logic bugs).

### B. Context Assembly (Context Engineering)
For Git reviews, the tool doesn't just send the raw diff lines (which lacks context). It retrieves the diff AND extracts the current full content of modified files, appending them to the prompt. This allows the LLM to inspect how changes alter the wider system architecture and class inheritance trees.

### C. Output Validation (Pydantic Schema)
The output is constrained using OpenAI's Structured Outputs, mapping the response directly to the Pydantic schemas. If the model output violates the schema (e.g., incorrect severity, line number formats, or missing summary), a validation exception is triggered, and a fallback manual validation ensures recovery or clear error logging.

```json
{
  "overall_score": 8,
  "summary": "Project-wide review summary",
  "file_reviews": [
    {
      "file_path": "auth.py",
      "score": 7,
      "summary": "Cohesive class structure, but exposes hardcoded token variables.",
      "issues": [
        {
          "file_path": "auth.py",
          "start_line": 12,
          "end_line": 12,
          "severity": "critical",
          "category": "Security",
          "title": "Hardcoded authentication token",
          "description": "API token stored as a class-level string variable.",
          "suggestion": "Extract token to environment variables.",
          "code_patch": "..."
        }
      ]
    }
  ]
)
```

---

## 🧪 Testing

To run the unit tests:
```bash
pytest
```
Or use the standard python test runner:
```bash
python -m unittest tests/test_reviewer.py
```
