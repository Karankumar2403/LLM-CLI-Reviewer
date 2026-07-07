import json
from typing import Dict, Optional, Any
from openai import OpenAI
from llm_reviewer.config import Config
from llm_reviewer.models import ProjectReview

class OpenAIReviewerClient:
    """Handles communication with the OpenAI API, prompt construction, and response validation."""
    
    def __init__(self, config: Config):
        self.config = config
        self.config.validate()
        self.client = OpenAI(api_key=self.config.api_key)

    def _get_llm_response(self, system_prompt: str, user_prompt: str) -> ProjectReview:
        """Sends prompt to OpenAI and enforces validation via Pydantic ProjectReview schema."""
        model = self.config.model
        
        try:
            # Attempt to use OpenAI's native Structured Outputs parsing (supported in newer SDKs)
            completion = self.client.beta.chat.completions.parse(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format=ProjectReview,
            )
            parsed_response = completion.choices[0].message.parsed
            if parsed_response is not None:
                return parsed_response
            
            # If parsing succeeded but response is None, raise error to trigger fallback
            raise ValueError("Structured parsing returned empty response.")
            
        except (AttributeError, Exception) as e:
            # Fallback for older SDK versions or if parsing fails: request raw JSON and validate manually
            fallback_system_prompt = system_prompt + "\n\nYou MUST return a JSON object that adheres exactly to the schema of ProjectReview."
            
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": fallback_system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            raw_content = response.choices[0].message.content
            if not raw_content:
                raise ValueError("OpenAI returned an empty response.")
                
            # Parse and validate against the Pydantic model
            data = json.loads(raw_content)
            return ProjectReview.model_validate(data)

    def review_files(self, files: Dict[str, str]) -> ProjectReview:
        """Reviews a set of full files."""
        system_prompt = self.config.get_system_prompt()
        
        # Build structured user prompt with files context
        user_prompt_parts = [
            "Please review the following files for structural issues, OOP design, SOLID principles, security, and bugs:\n"
        ]
        
        for file_path, content in files.items():
            user_prompt_parts.append(f"--- START OF FILE: {file_path} ---")
            user_prompt_parts.append(content)
            user_prompt_parts.append(f"--- END OF FILE: {file_path} ---\n")
            
        user_prompt = "\n".join(user_prompt_parts)
        return self._get_llm_response(system_prompt, user_prompt)

    def review_diff(self, diff: str, files_context: Dict[str, str]) -> ProjectReview:
        """Reviews a git diff along with the file contents as additional context."""
        system_prompt = self.config.get_system_prompt()
        
        # Build structured user prompt including the diff and file context
        user_prompt_parts = [
            "Please review the following Git diff. Focus on the changes introduced, and ensure they follow OOP principles, SOLID guidelines, and do not introduce bugs/security issues.",
            "\n--- GIT DIFF START ---",
            diff,
            "--- GIT DIFF END ---\n",
        ]
        
        if files_context:
            user_prompt_parts.append("For context, here are the full contents of the modified files:")
            for file_path, content in files_context.items():
                user_prompt_parts.append(f"\n--- FILE: {file_path} ---")
                user_prompt_parts.append(content)
                user_prompt_parts.append(f"--- END FILE: {file_path} ---")
                
        user_prompt = "\n".join(user_prompt_parts)
        return self._get_llm_response(system_prompt, user_prompt)
