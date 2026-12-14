"""Abstract base classes and concrete data models for quiz questions."""

from abc import ABC, abstractmethod
from typing import List


class Question(ABC):
    """Abstract base class for all quiz question types."""

    def __init__(
        self,
        question_id: str,
        pack_id: str,
        q_type: str,
        prompt: str,
        tags: List[str] | None = None,
        difficulty: str = "medium",
    ) -> None:
        self.id = question_id
        self.pack_id = pack_id
        self.q_type = q_type
        self.prompt = prompt
        self.tags = tags or []
        self.difficulty = difficulty

    @abstractmethod
    def get_summary_text(self) -> str:
        """Return a short one-line summary of the question for review lists."""
        raise NotImplementedError


class HitMeQuestion(Question):
    """Active recall free-response question with local concept matching."""

    def __init__(
        self,
        question_id: str,
        pack_id: str,
        prompt: str,
        model_answer: str,
        key_concepts: List[str],
        bullet_points: List[str] | None = None,
        tags: List[str] | None = None,
        difficulty: str = "medium",
    ) -> None:
        super().__init__(
            question_id=question_id,
            pack_id=pack_id,
            q_type="hit_me",
            prompt=prompt,
            tags=tags,
            difficulty=difficulty,
        )
        self.model_answer = model_answer
        self.key_concepts = key_concepts
        self.bullet_points = bullet_points or []

    def get_summary_text(self) -> str:
        text = self.prompt.strip().replace("\n", " ")
        return text[:90] + "..." if len(text) > 90 else text


class MultipleChoiceQuestion(Question):
    """Four-option multiple-choice question with distractor explanations."""

    def __init__(
        self,
        question_id: str,
        pack_id: str,
        prompt: str,
        options: List[str],
        correct_index: int,
        explanation: str,
        distractor_notes: List[str] | None = None,
        tags: List[str] | None = None,
        difficulty: str = "medium",
    ) -> None:
        super().__init__(
            question_id=question_id,
            pack_id=pack_id,
            q_type="mcq",
            prompt=prompt,
            tags=tags,
            difficulty=difficulty,
        )
        self.options = options
        self.correct_index = correct_index
        self.explanation = explanation
        self.distractor_notes = distractor_notes or []

    def get_summary_text(self) -> str:
        text = self.prompt.strip().replace("\n", " ")
        return text[:90] + "..." if len(text) > 90 else text


class ScenarioQuestion(Question):
    """Multi-part applied design or troubleshooting scenario with rubric."""

    def __init__(
        self,
        question_id: str,
        pack_id: str,
        prompt: str,
        scenario_context: str,
        parts: List[str],
        rubric_items: List[str],
        model_solution: str,
        tags: List[str] | None = None,
        difficulty: str = "hard",
    ) -> None:
        super().__init__(
            question_id=question_id,
            pack_id=pack_id,
            q_type="scenario",
            prompt=prompt,
            tags=tags,
            difficulty=difficulty,
        )
        self.scenario_context = scenario_context
        self.parts = parts
        self.rubric_items = rubric_items
        self.model_solution = model_solution

    def get_summary_text(self) -> str:
        text = self.prompt.strip().replace("\n", " ")
        return text[:90] + "..." if len(text) > 90 else text
