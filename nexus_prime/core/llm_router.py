import logging
from typing import Any, Dict, List, Optional
from litellm import completion
import litellm

logger = logging.getLogger(__name__)

class LLMRouter:
    """
    Universal LLM Support Router.
    Handles model routing, tracking tokens, and fallback mechanisms using litellm.
    """
    def __init__(
        self,
        primary_model: str = "gpt-4o",
        fallback_models: Optional[List[str]] = None
    ):
        self.primary_model = primary_model
        self.fallback_models = fallback_models or []
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.total_tokens = 0
        
    def completion(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None, **kwargs) -> Any:
        """
        Execute completion using primary model, fallback to others if it fails.
        """
        # Calculate tokens beforehand to warn about context window
        try:
            tokens_used = litellm.token_counter(model=self.primary_model, messages=messages)
            if tokens_used > 8000:
                logger.warning(f"Context window large: {tokens_used} tokens used in prompt.")
        except Exception:
            pass

        models_to_try = [self.primary_model] + self.fallback_models
        last_error = None
        
        for model in models_to_try:
            try:
                logger.debug(f"Attempting completion with model: {model}")
                response = completion(
                    model=model,
                    messages=messages,
                    tools=tools,
                    **kwargs
                )
                
                # Track tokens
                if hasattr(response, "usage") and response.usage:
                    self.prompt_tokens += getattr(response.usage, "prompt_tokens", 0)
                    self.completion_tokens += getattr(response.usage, "completion_tokens", 0)
                    self.total_tokens += getattr(response.usage, "total_tokens", 0)
                    
                return response
            except Exception as e:
                logger.warning(f"Model {model} failed: {e}")
                last_error = e
                
        # If all fail
        logger.error(f"All models failed. Last error: {last_error}")
        raise last_error

    def get_token_usage(self) -> Dict[str, int]:
        """
        Return the current token usage statistics.
        """
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens
        }
