from abc import ABC, abstractmethod


class LLMProvider(ABC):

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None
    ) -> str:
        """Generate a text response from the supplied prompts."""
        pass