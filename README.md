# StrictDocSchema: Deterministic AST & LLM Tool Schema Generator

## The Problem
Developers building agentic AI systems frequently struggle with converting Python function docstrings and type annotations into robust, compliant JSON schemas (such as OpenAI/Anthropic/MCP tool-calling formats). 
- Standard libraries like `inspect` or basic `pydantic` wrappers often lose nuanced parameter descriptions from Google/Sphinx/NumPy style docstrings.
- LLMs fail to invoke tools correctly when parameter constraints, types, or nested objects are ambiguous or poorly typed in generated schemas.
- Manual schema crafting is brittle and tedious.

## Why Python Package Shape?
Python is the native language for the vast majority of agentic AI tool definitions. A dedicated parsing pipeline utilizing Python's built-in `ast` module combined with docstring parsers (`docstring-parser`) and type hint introspection guarantees zero-dependency runtime correctness, while retaining an optional, provider-agnostic adapter boundary for LLM-assisted semantic enhancement.

## Setup and Usage (Zero API Keys Required)
Clone the repository and run the test suite or CLI against local fixtures.

```bash
# Install dependencies
pip install -r requirements.txt

# Run the test suite using zero-mock/fixture data
pytest -v

# Run the CLI against a sample python module
python -m strictdoc_schema.cli fixtures/sample_tools.py
```

## Optional Real LLM Adapter
If you wish to use an LLM (such as Google Gemini via `google-genai` or any compatible provider) to semantically enrich parameter descriptions that are missing from docstrings:

1. Install optional dependencies: `pip install google-genai`
2. Set your environment variable: `export GEMINI_API_KEY="your-api-key"`
3. Pass the flag to the CLI: `python -m strictdoc_schema.cli fixtures/sample_tools.py --use-gemini`

---
