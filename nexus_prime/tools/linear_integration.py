import os
import questionary
import httpx
from typing import Any, Dict, List
from .base import BaseTool, register_tool

@register_tool
class LinearIntegrationTool(BaseTool):
    name = "linear_integration"
    description = "Manage issues, sprints, and team velocity trackers via the Linear API."

    def execute(self, action: str, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Execute a Linear operation.

        Args:
            action (str): Action to perform ('get_issues', 'create_issue', 'update_issue').
            **kwargs: Arguments specific to the action.

        Returns:
            Any: The result of the operation.
        """
        if not isinstance(action, str) or not action.strip():
            raise ValueError("The 'action' parameter must be a non-empty string.")

        api_key = os.getenv("LINEAR_API_KEY")
        if not api_key:
            raise ValueError("LINEAR_API_KEY environment variable is not set.")

        state_modifying_actions = ["create_issue", "update_issue"]
        
        if action in state_modifying_actions:
            from nexus_prime.core.security_filter import requires_explicit_consent
            if not requires_explicit_consent("linear_integration", {"action": action, **kwargs}):
                return {"status": "Execution aborted by user or security policy."}

        headers = {
            "Authorization": api_key,
            "Content-Type": "application/json"
        }

        if action == "get_issues":
            limit = kwargs.get("limit", 10)
            query = """
            query {
              issues(first: %d) {
                nodes {
                  id
                  title
                  state { name }
                }
              }
            }
            """ % limit
            
            try:
                response = httpx.post(
                    "https://api.linear.app/graphql",
                    json={"query": query},
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                raise RuntimeError(f"Linear API error: {e}")

        elif action == "create_issue":
            team_id = kwargs.get("team_id")
            title = kwargs.get("title")
            description = kwargs.get("description", "")
            if not team_id or not title:
                raise ValueError("Parameters 'team_id' and 'title' are required for 'create_issue'.")
            
            mutation = """
            mutation {
              issueCreate(input: {
                teamId: "%s",
                title: "%s",
                description: "%s"
              }) {
                success
                issue { id title }
              }
            }
            """ % (team_id, title, description)
            
            try:
                response = httpx.post(
                    "https://api.linear.app/graphql",
                    json={"query": mutation},
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                raise RuntimeError(f"Linear API error: {e}")

        elif action == "update_issue":
            issue_id = kwargs.get("issue_id")
            state_id = kwargs.get("state_id")
            if not issue_id or not state_id:
                raise ValueError("Parameters 'issue_id' and 'state_id' are required for 'update_issue'.")
                
            mutation = """
            mutation {
              issueUpdate(
                id: "%s",
                input: { stateId: "%s" }
              ) {
                success
                issue { id title state { name } }
              }
            }
            """ % (issue_id, state_id)
            
            try:
                response = httpx.post(
                    "https://api.linear.app/graphql",
                    json={"query": mutation},
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                raise RuntimeError(f"Linear API error: {e}")

        else:
            raise ValueError(f"Unsupported action: '{action}'")
