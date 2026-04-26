import os
import questionary
from typing import Any, Dict, Optional, List
from github import Github
from github.GithubException import GithubException
from .base import BaseTool, register_tool

@register_tool
class GithubOpsTool(BaseTool):
    name = "github_ops"
    description = "Perform various interactions with GitHub repositories (issues and pull requests)."

    def __init__(self) -> None:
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
            action (str): The action to perform (e.g., 'get_repo_info', 'get_issues', 'create_issue', 'update_issue', 'close_issue', 'get_prs', 'create_pr', 'merge_pr', 'close_pr').
            repo_name (str): The repository name in the format 'owner/repo'.
            **kwargs: Additional arguments for specific actions.

        Returns:
            Dict[str, Any]: The result of the operation.
        """
        if not isinstance(action, str) or not action.strip():
            raise ValueError("The 'action' parameter must be a non-empty string.")
        if not isinstance(repo_name, str) or not repo_name.strip():
            raise ValueError("The 'repo_name' parameter must be a non-empty string.")

        # State-modifying actions require explicit consent
        state_modifying_actions = [
            "create_issue", "update_issue", "close_issue",
            "create_pr", "merge_pr", "close_pr"
        ]

        if action in state_modifying_actions:
            from nexus_prime.core.security_filter import requires_explicit_consent
            if not requires_explicit_consent(f"github_ops.{action}", {"repo_name": repo_name, **kwargs}):
                return {"status": "Execution aborted by user or security policy."}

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
                result: List[Dict[str, Any]] = []
                for idx, issue in enumerate(issues):
                    if issue.pull_request is not None:
                        continue # Skip PRs returned as issues
                    if len(result) >= limit:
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

            elif action == "update_issue":
                issue_number = kwargs.get("issue_number")
                if not issue_number:
                    raise ValueError("The 'issue_number' parameter is required.")
                issue = repo.get_issue(number=int(issue_number))
                
                title = kwargs.get("title", issue.title)
                body = kwargs.get("body", issue.body)
                issue.edit(title=title, body=body)
                return {"number": issue.number, "status": "updated", "url": issue.html_url}

            elif action == "close_issue":
                issue_number = kwargs.get("issue_number")
                if not issue_number:
                    raise ValueError("The 'issue_number' parameter is required.")
                issue = repo.get_issue(number=int(issue_number))
                issue.edit(state="closed")
                return {"number": issue.number, "status": "closed"}

            elif action == "get_prs":
                state = kwargs.get("state", "open")
                limit = kwargs.get("limit", 10)
                prs = repo.get_pulls(state=state)
                pr_result: List[Dict[str, Any]] = []
                for idx, pr in enumerate(prs):
                    if idx >= limit:
                        break
                    pr_result.append({
                        "number": pr.number,
                        "title": pr.title,
                        "state": pr.state,
                        "url": pr.html_url
                    })
                return {"pull_requests": pr_result}

            elif action == "create_pr":
                title = kwargs.get("title")
                body = kwargs.get("body", "")
                head = kwargs.get("head")
                base = kwargs.get("base")
                if not title or not head or not base:
                    raise ValueError("Parameters 'title', 'head', and 'base' are required.")
                
                pr = repo.create_pull(title=title, body=body, head=head, base=base)
                return {
                    "number": pr.number,
                    "title": pr.title,
                    "url": pr.html_url
                }

            elif action == "merge_pr":
                pr_number = kwargs.get("pr_number")
                merge_method = kwargs.get("merge_method", "merge")
                if not pr_number:
                    raise ValueError("The 'pr_number' parameter is required.")
                pr = repo.get_pull(number=int(pr_number))
                status = pr.merge(merge_method=merge_method)
                return {"number": pr.number, "merged": status.merged, "message": status.message}

            elif action == "close_pr":
                pr_number = kwargs.get("pr_number")
                if not pr_number:
                    raise ValueError("The 'pr_number' parameter is required.")
                pr = repo.get_pull(number=int(pr_number))
                pr.edit(state="closed")
                return {"number": pr.number, "status": "closed"}

            else:
                raise ValueError(f"Unsupported action: '{action}'")

        except GithubException as e:
            error_msg = e.data.get('message', str(e)) if isinstance(e.data, dict) else str(e)
            raise RuntimeError(f"GitHub API error: {error_msg}")
        except Exception as e:
            raise RuntimeError(f"GitHub operation failed: {e}")
