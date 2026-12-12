import ast
import inspect
import typing
from typing import get_type_hints, Any, Callable, Dict, List, Optional
from docstring_parser import parse as parse_docstring, Docstring

class ParameterInfo:
    def __init__(self, name: str, annotation: Any, description: str, required: bool, default: Any = inspect.Parameter.empty):
        self.name = name
        self.annotation = annotation
        self.description = description
        self.required = required
        self.default = default

class FunctionToolSpec:
    def __init__(self, name: str, description: str, parameters: List[ParameterInfo]):
        self.name = name
        self.description = description
        self.parameters = parameters

def python_type_to_json_type(ann: Any) -> Dict[str, Any]:
    if ann == inspect.Parameter.empty or ann == Any:
        return {"type": "string"}
    
    origin = typing.get_origin(ann)
    args = typing.get_args(ann)

    if origin is list or origin is List:
        item_type = args[0] if args else Any
        return {
            "type": "array",
            "items": python_type_to_json_type(item_type)
        }
    
    if origin is dict or origin is Dict:
        return {"type": "object"}

    if origin is UnionType or str(origin).endswith("Union"):
        # Handle Optional (Union[X, NoneType])
        non_none_args = [arg for arg in args if arg is not type(None)]
        if len(non_none_args) == 1:
            return python_type_to_json_type(non_none_args[0])
        return {"type": "string"}

    if ann is str:
        return {"type": "string"}
    elif ann is int:
        return {"type": "integer"}
    elif ann is float:
        return {"type": "number"}
    elif ann is bool:
        return {"type": "boolean"}
    
    # Fallback for complex or custom classes
    return {"type": "string"}

def parse_function(func: Callable) -> FunctionToolSpec:
    sig = inspect.signature(func)
    try:
        hints = get_type_hints(func)
    except Exception:
        hints = {}

    doc_raw = inspect.getdoc(func) or ""
    parsed_doc = parse_docstring(doc_raw)

    param_docs = {p.arg_name: p.description for p in parsed_doc.params}
    
    # Extract short/long description
    full_desc = parsed_doc.short_description or ""
    if parsed_doc.long_description:
        full_desc += f"\n\n{parsed_doc.long_description}"

    parameters = []
    for name, param in sig.parameters.items():
        if name in ("self", "cls"):
            continue
        
        annotation = hints.get(name, param.annotation)
        description = param_docs.get(name, f"Parameter {name}")
        required = param.default == inspect.Parameter.empty
        
        parameters.append(ParameterInfo(
            name=name,
            annotation=annotation,
            description=description,
            required=required,
            default=param.default
        ))

    return FunctionToolSpec(
        name=func.__name__,
        description=full_desc.strip(),
        parameters=parameters
    )

def parse_module_file(file_path: str) -> List[FunctionToolSpec]:
    with open(file_path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=file_path)

    namespace = {}
    exec(compile(tree, file_path, "<ast>"), namespace)

    specs = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            func = namespace.get(node.name)
            if func and callable(func):
                specs.append(parse_function(func))
    return specs
