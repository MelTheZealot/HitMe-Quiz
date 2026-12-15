"""Topic pack container model."""

from typing import List
from src.models.base import Question


class TopicPack:
    """Represents a modular JSON topic pack of study questions."""

    def __init__(
        self,
        pack_id: str,
        title: str,
        description: str,
        order: int,
        questions: List[Question],
        enabled: bool = True,
        default_enabled: bool = True,
    ) -> None:
        self.pack_id = pack_id
        self.title = title
        self.description = description
        self.order = order
        self.questions = questions
        self.enabled = enabled
        self.default_enabled = default_enabled

    def count_by_type(self, q_type: str) -> int:
        """Return the number of questions matching a given type."""
        return sum(1 for q in self.questions if q.q_type == q_type)
