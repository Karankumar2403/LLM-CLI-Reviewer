from setuptools import setup, find_packages

setup(
    name="llm-reviewer",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "openai>=1.0.0",
        "pydantic>=2.0.0",
        "click>=8.0.0",
        "rich>=13.0.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "llm-review=llm_reviewer.cli:main",
        ],
    },
    author="Karankumar2403",
    description="An LLM-powered command-line tool utilizing the OpenAI API to perform structural code analysis.",
    python_requires=">=3.8",
)
