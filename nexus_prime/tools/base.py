from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, Type

class BaseTool(ABC):
    """
    Abstract base class for all tools.
    """
    name: str
    description: str

    @abstractmethod
    def execute(self, *args: Any, **kwargs: Any) -> Any:
        """
        Execute the tool with the given arguments.
        """
        pass

class ToolRegistry:
    """
    Dynamic registry for tools.
    """
    def __init__(self) -> None:
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """
        Register a tool instance.
        """
        if tool.name in self._tools:
            raise ValueError(f"Tool with name '{tool.name}' is already registered.")
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> BaseTool:
        """
        Retrieve a tool by name.
        """
        if name not in self._tools:
            raise KeyError(f"Tool with name '{name}' not found.")
        return self._tools[name]

    def list_tools(self) -> Dict[str, str]:
        """
        List all registered tools and their descriptions.
        """
        return {name: tool.description for name, tool in self._tools.items()}

# Global registry instance
registry = ToolRegistry()

def register_tool(cls: Type[BaseTool]) -> Type[BaseTool]:
    """
    Decorator to automatically instantiate and register a tool class.
    """
    try:
        instance = cls()
        registry.register(instance)
    except Exception as e:
        raise RuntimeError(f"Failed to register tool {cls.__name__}: {e}")
    return cls
