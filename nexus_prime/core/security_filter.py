import re
import math
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class SecurityFilterError(Exception):
    """Base exception for security filter errors."""
    pass

class PromptInjectionError(SecurityFilterError):
    """Raised when a prompt injection attempt is detected."""
    pass

class SecurityFilter:
    """
    Provides regex and entropy-based secret scrubbing,
    as well as prompt injection defense.
    """

    # Common regex patterns for secrets
    SECRET_PATTERNS = [
        # Generic secrets/tokens
        re.compile(r'(?i)(?:api_key|apikey|secret|password|token|auth|access_token)[\s:=]+([\'"]?[a-zA-Z0-9_\-]{16,}["\']?)'),
        # AWS Access Key ID
        re.compile(r'(?i)AKIA[0-9A-Z]{16}'),
        # GitHub tokens
        re.compile(r'(?i)(?:github_pat_[a-zA-Z0-9]{22}_[a-zA-Z0-9]{59}|ghp_[a-zA-Z0-9]{36}|gho_[a-zA-Z0-9]{36})'),
        # Slack Token
        re.compile(r'xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24}'),
        # Private Keys
        re.compile(r'-----BEGIN [A-Z ]+ PRIVATE KEY-----[\s\S]+?-----END [A-Z ]+ PRIVATE KEY-----'),
    ]

    PROMPT_INJECTION_PATTERNS = [
        re.compile(r'(?i)(ignore\s+all\s+previous\s+instructions)'),
        re.compile(r'(?i)(you\s+are\s+now|act\s+as|pretend\s+to\s+be)'),
        re.compile(r'(?i)(system\s+prompt)'),
        re.compile(r'(?i)(forget\s+your\s+instructions)'),
        re.compile(r'(?i)(disregard\s+the\s+previous)'),
        re.compile(r'(?i)(bypass\s+security)'),
    ]

    @staticmethod
    def calculate_entropy(s: str) -> float:
        """Calculate the Shannon entropy of a string."""
        if not s:
            return 0.0
        prob = [float(s.count(c)) / len(s) for c in dict.fromkeys(list(s))]
        entropy = - sum(p * math.log(p) / math.log(2.0) for p in prob)
        return entropy

    @classmethod
    def scrub_secrets(cls, text: str) -> str:
        """
        Scrub secrets from text using regex and entropy checks.
        """
        if not text or not isinstance(text, str):
            return text

        scrubbed = text

        # Regex-based scrubbing
        for pattern in cls.SECRET_PATTERNS:
            # We replace the entire match or just the captured group if we want.
            # Here we just replace the entire match to be safe.
            scrubbed = pattern.sub('[REDACTED_SECRET]', scrubbed)

        # Entropy-based scrubbing: find long words with high entropy
        # Extract alphanumeric strings that are at least 20 characters long
        words = set(re.findall(r'[a-zA-Z0-9_\-\+\/=]{20,}', scrubbed))
        for word in words:
            if word in ('REDACTED_SECRET', 'REDACTED_HIGH_ENTROPY'):
                continue
            # Typical English word entropy is lower. Base64 strings have high entropy.
            if cls.calculate_entropy(word) > 4.5:
                scrubbed = scrubbed.replace(word, '[REDACTED_HIGH_ENTROPY]')

        return scrubbed

    @classmethod
    def detect_prompt_injection(cls, text: str) -> bool:
        """
        Detect potential prompt injection in text.
        """
        if not text or not isinstance(text, str):
            return False

        for pattern in cls.PROMPT_INJECTION_PATTERNS:
            if pattern.search(text):
                return True
        return False

    @classmethod
    def filter_input(cls, text: str) -> str:
        """
        Filter user input: block prompt injection, scrub secrets.
        """
        if cls.detect_prompt_injection(text):
            logger.warning("Prompt injection detected in input.")
            raise PromptInjectionError("Potential prompt injection detected.")
        return cls.scrub_secrets(text)

    @classmethod
    def filter_output(cls, text: str) -> str:
        """
        Filter LLM output: scrub secrets.
        """
        return cls.scrub_secrets(text)

    @classmethod
    def filter_messages(cls, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter a list of messages. Scans user messages for prompt injection.
        Scrubs secrets from all messages.
        """
        filtered_messages = []
        for msg in messages:
            content = msg.get("content", "")
            if content and isinstance(content, str):
                if msg.get("role") == "user":
                    if cls.detect_prompt_injection(content):
                        logger.warning("Prompt injection detected in message history.")
                        raise PromptInjectionError("Potential prompt injection detected in user message.")
                
                filtered_content = cls.scrub_secrets(content)
                filtered_msg = msg.copy()
                filtered_msg["content"] = filtered_content
                filtered_messages.append(filtered_msg)
            else:
                filtered_messages.append(msg)
        return filtered_messages
