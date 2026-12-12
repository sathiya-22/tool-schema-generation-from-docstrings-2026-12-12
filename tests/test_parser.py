import os
import pytest
from strictdoc_schema.parser import parse_module_file
from strictdoc_schema.schema import generate_tool_schema, MockLLMAdapter

def test_parse_and_generate_schema():
    fixture_path = os.path.join(os.path.dirname(__file__), "../fixtures/sample_tools.py")
    specs = parse_module_file(fixture_path)
    
    assert len(specs) == 2
    
    # Test first tool (query_database)
    q_spec = specs[0]
    assert q_spec.name == "query_database"
    assert len(q_spec.parameters) == 3
    
    schema = generate_tool_schema(q_spec, llm_adapter=MockLLMAdapter())
    
    assert schema["type"] == "function"
    assert schema["function"]["name"] == "query_database"
    props = schema["function"]["parameters"]["properties"]
    
    assert props["sql_query"]["type"] == "string"
    assert "SQL SELECT query" in props["sql_query"]["description"]
    
    assert props["limit"]["type"] == "integer"
    assert "sql_query" in schema["function"]["parameters"]["required"]
    assert "limit" not in schema["function"]["parameters"]["required"]

def test_missing_param_doc_fallback():
    fixture_path = os.path.join(os.path.dirname(__file__), "../fixtures/sample_tools.py")
    specs = parse_module_file(fixture_path)
    
    # send_notification has missing tags docstring parameter
    n_spec = specs[1]
    schema = generate_tool_schema(n_spec, llm_adapter=MockLLMAdapter())
    
    props = schema["function"]["parameters"]["properties"]
    assert "Mock LLM" in props["tags"]["description"]
    assert props["tags"]["type"] == "array"
