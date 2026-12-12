from typing import Dict, Any, Optional, Protocol
from .parser import FunctionToolSpec, python_type_to_json_type

class LLMAdapter(Protocol):
    def enhance_description(self, param_name: str, current_desc: str) -> str:
        ...

class MockLLMAdapter:
    """Fixture-based adapter requiring zero API keys."""
    def enhance_description(self, param_name: str, current_desc: str) -> str:
        if not current_desc or current_desc.startswith("Parameter"):
            return f"[Enriched by Mock LLM]: Validated argument for {param_name}"
        return current_desc

class GeminiLLMAdapter:
    """Optional real LLM adapter using google-genai SDK."""
    def __init__(self, api_key: str):
        try:
            from google import genai
            self.client = genai.Client(api_key=api_key)
        except ImportError:
            raise ImportError("Please install google-genai package to use GeminiLLMAdapter.")

    def enhance_description(self, param_name: str, current_desc: str) -> str:
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Improve this tool parameter description for clarity and LLM tool calling context. Parameter: {param_name}. Description: {current_desc}. Return only the improved description string."
        )
        return response.text.strip()

def generate_tool_schema(spec: FunctionToolSpec, llm_adapter: Optional[LLMAdapter] = None) -> Dict[str, Any]:
    properties = {}
    required = []

    for param in spec.parameters:
        desc = param.description
        if llm_adapter:
            desc = llm_adapter.enhance_description(param.name, desc)

        prop_schema = python_type_to_json_type(param.annotation)
        prop_schema["description"] = desc
        
        properties[param.name] = prop_schema
        if param.required:
            required.append(param.name)

    schema = {
        "type": "function",
        "function": {
            "name": spec.name,
            "description": spec.description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }
    }
    return schema
