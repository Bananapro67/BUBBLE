import inspect
from nexus_prime.tools.web_search import WebSearchTool

def get_tool_schema(tool):
    sig = inspect.signature(tool.execute)
    properties = {}
    required = []
    for name, param in sig.parameters.items():
        if name == "kwargs" or name == "self":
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

print(get_tool_schema(WebSearchTool()))
