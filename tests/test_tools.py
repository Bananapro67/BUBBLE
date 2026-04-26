import os
import pytest
from unittest.mock import patch, MagicMock

from nexus_prime.tools import (
    registry,
    WebSearchTool,
    FileReadTool,
    FileWriteTool,
    BashExecuteTool,
    GithubOpsTool
)

def test_tool_registration():
    tools = registry.list_tools()
    assert "web_search" in tools
    assert "file_read" in tools
    assert "file_write" in tools
    assert "bash_execute" in tools
    assert "github_ops" in tools

def test_web_search_tool():
    tool = registry.get_tool("web_search")
    
    # Simple query check (might hit network, but duckduckgo is usually fast/free)
    results = tool.execute(query="test", max_results=2)
    assert isinstance(results, list)
    assert len(results) <= 2
    if len(results) > 0:
        assert "title" in results[0]
        assert "href" in results[0]

def test_file_ops_tools(tmp_path):
    write_tool = registry.get_tool("file_write")
    read_tool = registry.get_tool("file_read")
    
    test_file = tmp_path / "test.txt"
    test_path = str(test_file)
    
    # Test Write
    msg = write_tool.execute(file_path=test_path, content="Hello World")
    assert "Successfully" in msg
    
    # Test Read
    content = read_tool.execute(file_path=test_path)
    assert content == "Hello World"
    
    # Test Append
    write_tool.execute(file_path=test_path, content=" Again", append=True)
    content2 = read_tool.execute(file_path=test_path)
    assert content2 == "Hello World Again"

    # Test Error cases
    with pytest.raises(ValueError):
        read_tool.execute(file_path="")
    
    with pytest.raises(FileNotFoundError):
        read_tool.execute(file_path=str(tmp_path / "nonexistent.txt"))
        
    with pytest.raises(ValueError):
        write_tool.execute(file_path="", content="data")
        
    with pytest.raises(ValueError):
        write_tool.execute(file_path=test_path, content=None)

@patch("nexus_prime.tools.system_ops.questionary.confirm")
def test_file_write_consent_denied(mock_confirm, tmp_path):
    mock_ask = MagicMock(return_value=False)
    mock_confirm.return_value.ask = mock_ask

    write_tool = registry.get_tool("file_write")
    sensitive_path = "/etc/test_config.conf"
    
    result = write_tool.execute(file_path=sensitive_path, content="test")
    assert result == "Execution aborted by user."
    mock_confirm.assert_called_once()
    
@patch("nexus_prime.tools.system_ops.questionary.confirm")
@patch("builtins.open", new_callable=MagicMock)
@patch("os.makedirs")
def test_file_write_consent_granted(mock_makedirs, mock_open, mock_confirm):
    mock_confirm.return_value.ask.return_value = True

    write_tool = registry.get_tool("file_write")
    sensitive_path = "/etc/test_config.conf"
    
    result = write_tool.execute(file_path=sensitive_path, content="test content")
    assert "Successfully wrote" in result
    mock_confirm.assert_called_once()
    mock_open.assert_called_once_with(sensitive_path, "w", encoding="utf-8")
    mock_open.return_value.__enter__.return_value.write.assert_called_once_with("test content")

def test_bash_execute_tool():
    tool = registry.get_tool("bash_execute")
    
    result = tool.execute(command="echo 'test'")
    assert result["returncode"] == 0
    assert result["stdout"].strip() == "test"
    
    result = tool.execute(command="exit 1")
    assert result["returncode"] == 1
    
    # Test Error cases
    with pytest.raises(ValueError):
        tool.execute(command="")
        
    with pytest.raises(RuntimeError, match="timed out"):
        tool.execute(command="sleep 2", timeout=1)

@patch("nexus_prime.tools.system_ops.questionary.confirm")
def test_bash_execute_consent_denied(mock_confirm):
    mock_confirm.return_value.ask.return_value = False
    tool = registry.get_tool("bash_execute")
    
    # 'rm' is a destructive command
    result = tool.execute(command="rm -rf /")
    assert result["stdout"] == "Execution aborted by user."
    assert result["returncode"] == 1
    mock_confirm.assert_called_once()

@patch("nexus_prime.tools.system_ops.questionary.confirm")
@patch("nexus_prime.tools.system_ops.subprocess.run")
def test_bash_execute_consent_granted(mock_run, mock_confirm):
    mock_confirm.return_value.ask.return_value = True
    mock_run_result = MagicMock()
    mock_run_result.stdout = "deleted"
    mock_run_result.stderr = ""
    mock_run_result.returncode = 0
    mock_run.return_value = mock_run_result
    
    tool = registry.get_tool("bash_execute")
    
    result = tool.execute(command="rm -rf /tmp/test")
    assert result["stdout"] == "deleted"
    assert result["returncode"] == 0
    mock_confirm.assert_called_once()
    mock_run.assert_called_once()

@patch("nexus_prime.core.security_filter.requires_explicit_consent", return_value=True)
@patch("nexus_prime.tools.github_ops.Github")
@patch.dict(os.environ, {"GITHUB_TOKEN": "fake_token"})
def test_github_ops_tool(mock_github, mock_consent):
    mock_client = MagicMock()
    mock_repo = MagicMock()
    mock_repo.full_name = "test/repo"
    mock_repo.stargazers_count = 10
    
    # Mock for get_issues
    mock_issue1 = MagicMock()
    mock_issue1.number = 1
    mock_issue1.title = "Issue 1"
    mock_issue1.state = "open"
    mock_issue1.html_url = "http://issue1"
    mock_issue1.pull_request = None
    
    mock_repo.get_issues.return_value = [mock_issue1]
    
    # Mock for create_issue
    mock_issue2 = MagicMock()
    mock_issue2.number = 2
    mock_issue2.title = "Issue 2"
    mock_issue2.html_url = "http://issue2"
    
    mock_repo.create_issue.return_value = mock_issue2
    
    mock_client.get_repo.return_value = mock_repo
    mock_github.return_value = mock_client
    
    tool = registry.get_tool("github_ops")
    
    # Test get_repo_info
    result = tool.execute(action="get_repo_info", repo_name="test/repo")
    assert result["name"] == "test/repo"
    assert result["stars"] == 10
    mock_client.get_repo.assert_called_with("test/repo")
    
    # Test get_issues
    result_issues = tool.execute(action="get_issues", repo_name="test/repo")
    assert "issues" in result_issues
    assert len(result_issues["issues"]) == 1
    assert result_issues["issues"][0]["title"] == "Issue 1"
    
    # Test create_issue
    result_create = tool.execute(action="create_issue", repo_name="test/repo", title="Issue 2", body="Body")
    assert result_create["number"] == 2
    assert result_create["title"] == "Issue 2"
    
    # Test Error cases
    with pytest.raises(ValueError):
        tool.execute(action="", repo_name="test/repo")
        
    with pytest.raises(ValueError):
        tool.execute(action="get_repo_info", repo_name="")
        
    with pytest.raises(RuntimeError, match="Unsupported action"):
        tool.execute(action="unknown_action", repo_name="test/repo")
        
    with pytest.raises(RuntimeError, match="The 'title' parameter is required"):
        tool.execute(action="create_issue", repo_name="test/repo")
