import os
from typing import Any, Dict
from github import Github
from github.GithubException import GithubException
from .base import BaseTool, register_tool

@register_tool
class GithubOpsTool(BaseTool):
    name = "github_ops"
    description = "Perform various interactions with GitHub repositories."

    def __init__(self) -> None:
        # It's better to fetch the token during execute to allow dynamic environment changes,
        # but initializing the client lazily is also fine.
        pass

    def _get_client(self) -> Github:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise ValueError("GITHUB_TOKEN environment variable is not set.")
        return Github(token)

    def execute(self, action: str, repo_name: str, **kwargs: Any) -> Dict[str, Any]:  # type: ignore[override]
        """
        Execute a GitHub operation.

        Args:
            action (str): The action to perform (e.g., 'get_repo_info', 'get_issues', 'create_issue').
            repo_name (str): The repository name in the format 'owner/repo'.
            **kwargs: Additional arguments for specific actions.

        Returns:
            Dict[str, Any]: The result of the operation.
        """
        if not isinstance(action, str) or not action.strip():
            raise ValueError("The 'action' parameter must be a non-empty string.")
        if not isinstance(repo_name, str) or not repo_name.strip():
            raise ValueError("The 'repo_name' parameter must be a non-empty string.")

        client = self._get_client()
        try:
            repo = client.get_repo(repo_name)

            if action == "get_repo_info":
                return {
                    "name": repo.full_name,
                    "description": repo.description,
                    "stars": repo.stargazers_count,
                    "forks": repo.forks_count,
                    "url": repo.html_url
                }

            elif action == "get_issues":
                state = kwargs.get("state", "open")
                limit = kwargs.get("limit", 10)
                issues = repo.get_issues(state=state)
                result = []
                for idx, issue in enumerate(issues):
                    if idx >= limit:
                        break
                    result.append({
                        "number": issue.number,
                        "title": issue.title,
                        "state": issue.state,
                        "url": issue.html_url
                    })
                return {"issues": result}

            elif action == "create_issue":
                title = kwargs.get("title")
                body = kwargs.get("body", "")
                if not title:
                    raise ValueError("The 'title' parameter is required to create an issue.")
                
                issue = repo.create_issue(title=title, body=body)
                return {
                    "number": issue.number,
                    "title": issue.title,
                    "url": issue.html_url
                }

            else:
                raise ValueError(f"Unsupported action: '{action}'")

        except GithubException as e:
            raise RuntimeError(f"GitHub API error: {e.data.get('message', str(e))}")
        except Exception as e:
            raise RuntimeError(f"GitHub operation failed: {e}")
