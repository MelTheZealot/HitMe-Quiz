"""Smart retry queue for spaced re-presentation within a study session."""

import random
from typing import Dict, List

from src.models.base import Question
from src.models.session_state import AnswerResult


class RetryQueue:
    """Schedules questions and re-queues Wrong/Close items at smart intervals."""

    WRONG_DELAY = 2
    CLOSE_DELAY = 5
    MAX_RETRIES_PER_QUESTION = 3

    def __init__(self) -> None:
        self._queue: List[Question] = []
        self._retry_counts: Dict[str, int] = {}

    def load(self, questions: List[Question], shuffle: bool = True) -> None:
        """Initialize the queue with a list of questions."""
        self._queue = list(questions)
        if shuffle:
            random.shuffle(self._queue)
        self._retry_counts.clear()

    def is_empty(self) -> bool:
        return len(self._queue) == 0

    def remaining_count(self) -> int:
        return len(self._queue)

    def pop_next(self) -> Question | None:
        """Pop and return the next question, or None if queue is empty."""
        if not self._queue:
            return None
        return self._queue.pop(0)

    def schedule_outcome(self, question: Question, outcome: str) -> None:
        """Re-insert a question into the queue if marked Wrong or Close."""
        if outcome == AnswerResult.CORRECT:
            return

        retries = self._retry_counts.get(question.id, 0)
        if retries >= self.MAX_RETRIES_PER_QUESTION:
            return

        self._retry_counts[question.id] = retries + 1
        delay = self.WRONG_DELAY if outcome == AnswerResult.WRONG else self.CLOSE_DELAY
        insert_idx = min(delay, len(self._queue))
        self._queue.insert(insert_idx, question)
