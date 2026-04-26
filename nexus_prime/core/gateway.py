import logging
from rich.console import Console
from rich.panel import Panel

logger = logging.getLogger(__name__)
console = Console()

class MessageGateway:
    """
    Routes messages to various destinations (Terminal, Telegram, Discord, Webhook).
    """
    def __init__(self):
        pass

    def send_to_terminal(self, message: str, title: str = "Nexus Prime"):
        """Route message to the Terminal using rich."""
        console.print(Panel(message, title=title, expand=False))

    def send_to_telegram(self, message: str):
        """Stub for Telegram routing."""
        logger.info("Telegram routing not yet implemented. Message: %s", message)

    def send_to_discord(self, message: str):
        """Stub for Discord routing."""
        logger.info("Discord routing not yet implemented. Message: %s", message)

    def send_to_webhook(self, message: str, url: str):
        """Stub for Webhook routing."""
        logger.info("Webhook routing not yet implemented. Message: %s to %s", message, url)

    def route_message(self, message: str, destination: str = "terminal", **kwargs):
        """Route message to the specified destination."""
        if destination == "terminal":
            self.send_to_terminal(message, title=kwargs.get("title", "Nexus Prime"))
        elif destination == "telegram":
            self.send_to_telegram(message)
        elif destination == "discord":
            self.send_to_discord(message)
        elif destination == "webhook":
            url = kwargs.get("url")
            if not url:
                logger.error("Webhook destination requires a 'url' kwarg.")
            else:
                self.send_to_webhook(message, url)
        else:
            logger.warning("Unknown destination: %s. Falling back to terminal.", destination)
            self.send_to_terminal(message, title=kwargs.get("title", "Nexus Prime"))

gateway = MessageGateway()
