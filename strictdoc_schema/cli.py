import argparse
import json
import sys
import os
from .parser import parse_module_file
from .schema import generate_tool_schema, MockLLMAdapter, GeminiLLMAdapter

def main():
    parser = argparse.ArgumentParser(description="Generate strict JSON tool schemas from Python docstrings.")
    parser.add_argument("file", help="Path to Python file containing tools.")
    parser.add_argument("--use-gemini", action="store_true", help="Use optional Gemini LLM adapter for enhancement.")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"Error: File {args.file} not found.", file=sys.stderr)
        sys.exit(1)

    adapter = None
    if args.use_gemini:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("Error: GEMINI_API_KEY environment variable not set.", file=sys.stderr)
            sys.exit(1)
        adapter = GeminiLLMAdapter(api_key=api_key)
    else:
        adapter = MockLLMAdapter()

    try:
        specs = parse_module_file(args.file)
        schemas = [generate_tool_schema(spec, llm_adapter=adapter) for spec in specs]
        print(json.dumps(schemas, indent=2))
    except Exception as e:
        print(f"Error generating schemas: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
