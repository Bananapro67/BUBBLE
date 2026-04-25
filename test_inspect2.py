import inspect
from nexus_prime.tools.github_ops import GithubOpsTool

def get_tool_schema(tool):
    sig = inspect.signature(tool.execute)
    properties = {}
    required = []
    has_kwargs = False
    
    for name, param in sig.parameters.items():
        if name == "self":
            continue
        if param.kind == inspect.Parameter.VAR_KEYWORD:
            has_kwargs = True
            continue
            
        param_type = "string"
        if param.annotation == int:
            param_type = "integer"
        elif param.annotation == bool:
            param_type = "boolean"
        elif param.annotation == float:
            param_type = "number"
            
        properties[name] = {
            "type": param_type,
            "description": f"Parameter {name}"
        }
        if param.default == inspect.Parameter.empty:
            required.append(name)
            
    if has_kwargs:
        properties["kwargs"] = {
            "type": "object",
            "description": "Additional arguments for the action"
        }
            
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }
    }

print(get_tool_schema(GithubOpsTool()))
