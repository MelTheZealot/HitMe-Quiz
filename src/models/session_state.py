"""Session state and result tracking models."""

from dataclasses import dataclass, field
from typing import Dict, List


class AnswerResult:
    """Constants for self-graded and auto-graded question outcomes."""

    CORRECT = "correct"
    CLOSE = "close"
    WRONG = "wrong"


@dataclass
class SessionRecord:
    """Single answered question entry within a quiz session."""

    question_id: str
    pack_id: str
    q_type: str
    prompt_summary: str
    outcome: str
    user_input: str = ""


@dataclass
class SessionState:
    """Tracks live session metrics, streaks, and per-pack results."""

    mode: str = "hit_me"
    is_session_active: bool = False
    correct_count: int = 0
    close_count: int = 0
    wrong_count: int = 0
    current_streak: int = 0
    best_streak: int = 0
    records: List[SessionRecord] = field(default_factory=list)
    pack_stats: Dict[str, Dict[str, int]] = field(default_factory=dict)

    @property
    def total_answered(self) -> int:
        return self.correct_count + self.close_count + self.wrong_count

    @property
    def accuracy_percent(self) -> float:
        if self.total_answered == 0:
            return 0.0
        weighted = self.correct_count + 0.5 * self.close_count
        return round((weighted / self.total_answered) * 100.0, 1)

    def record_outcome(
        self,
        question_id: str,
        pack_id: str,
        q_type: str,
        prompt_summary: str,
        outcome: str,
        user_input: str = "",
    ) -> None:
        """Update session counters, streaks, and per-pack stats."""
        self.records.append(
            SessionRecord(
                question_id=question_id,
                pack_id=pack_id,
                q_type=q_type,
                prompt_summary=prompt_summary,
                outcome=outcome,
                user_input=user_input,
            )
        )

        if pack_id not in self.pack_stats:
            self.pack_stats[pack_id] = {"correct": 0, "close": 0, "wrong": 0}

        if outcome == AnswerResult.CORRECT:
            self.correct_count += 1
            self.current_streak += 1
            if self.current_streak > self.best_streak:
                self.best_streak = self.current_streak
            self.pack_stats[pack_id]["correct"] += 1
        elif outcome == AnswerResult.CLOSE:
            self.close_count += 1
            self.current_streak = 0
            self.pack_stats[pack_id]["close"] += 1
        else:
            self.wrong_count += 1
            self.current_streak = 0
            self.pack_stats[pack_id]["wrong"] += 1
