from abc import ABC, abstractmethod
from app.schemas import IntakeSummary


class LLMClient(ABC):
    @abstractmethod
    def summarize(self, answers: dict) -> IntakeSummary:
        """Summarize intake answers to structured JSON."""
        pass
