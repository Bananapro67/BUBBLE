import pytest
import os
from unittest.mock import patch, MagicMock

from nexus_prime.core.agent_loop import AgentLoop, AgentError, MaxRetriesExceededError
from nexus_prime.tools.base import BaseTool, register_tool, registry

# Create a mock tool for testing
@register_tool
class MathTool(BaseTool):
    name = "math_tool"
    description = "Add two numbers"

    def execute(self, a: int, b: int) -> int:
        if not isinstance(a, int) or not isinstance(b, int):
            raise ValueError("Arguments must be integers")
        return a + b

@register_tool
class FailingTool(BaseTool):
    name = "failing_tool"
    description = "Always fails"

    def execute(self) -> str:
        raise RuntimeError("I always fail")

@pytest.fixture
def agent():
    # Use a dummy model for testing, we'll mock litellm.completion
    return AgentLoop(model_name="test-model")

@patch("nexus_prime.core.agent_loop.completion")
def test_agent_loop_success(mock_completion, agent):
    # Mock LLM returning a final answer
    mock_message = MagicMock()
    mock_message.role = "assistant"
    mock_message.content = "The answer is 5"
    mock_message.tool_calls = None
    
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    
    mock_completion.return_value = mock_response
    
    result = agent.run("What is 2 + 3?")
    assert result == "The answer is 5"
    assert mock_completion.call_count == 1

@patch("nexus_prime.core.agent_loop.completion")
def test_agent_loop_tool_execution(mock_completion, agent):
    # First response: Call math_tool
    tool_call = MagicMock()
    tool_call.id = "call_1"
    tool_call.type = "function"
    tool_call.function.name = "math_tool"
    tool_call.function.arguments = '{"a": 2, "b": 3}'
    
    msg1 = MagicMock()
    msg1.role = "assistant"
    msg1.content = None
    msg1.tool_calls = [tool_call]
    
    resp1 = MagicMock()
    resp1.choices = [MagicMock(message=msg1)]
    
    # Second response: Final answer
    msg2 = MagicMock()
    msg2.role = "assistant"
    msg2.content = "The answer is 5"
    msg2.tool_calls = None
    
    resp2 = MagicMock()
    resp2.choices = [MagicMock(message=msg2)]
    
    mock_completion.side_effect = [resp1, resp2]
    
    result = agent.run("What is 2 + 3?")
    assert result == "The answer is 5"
    assert mock_completion.call_count == 2

@patch("nexus_prime.core.agent_loop.completion")
def test_agent_loop_reflection_failure(mock_completion, agent):
    # Call failing_tool
    tool_call = MagicMock()
    tool_call.id = "call_fail"
    tool_call.type = "function"
    tool_call.function.name = "failing_tool"
    tool_call.function.arguments = '{}'
    
    msg = MagicMock()
    msg.role = "assistant"
    msg.content = None
    msg.tool_calls = [tool_call]
    
    resp = MagicMock()
    resp.choices = [MagicMock(message=msg)]
    
    # Keep returning tool call
    mock_completion.return_value = resp
    
    with pytest.raises(MaxRetriesExceededError, match="failed to self-correct"):
        agent.run("Use failing tool")

