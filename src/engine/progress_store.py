"""Local JSON persistence for user mastery stats and pack toggles."""

import json
from pathlib import Path
from typing import Dict, List

from src.engine.pack_loader import get_writable_root
from src.models.session_state import AnswerResult


class ProgressStore:
    """Reads and writes local mastery statistics to user_progress.json."""

    def __init__(self, file_path: Path | None = None) -> None:
        self.file_path = file_path or (get_writable_root() / "user_progress.json")
        self.has_saved_file = self.file_path.exists()
        self.data: dict = {
            "disabled_packs": [],
            "questions": {},
            "sessions_completed": 0,
        }
        self.load()

    def load(self) -> None:
        """Load progress from disk if present."""
        if not self.file_path.exists():
            return
        try:
            loaded = json.loads(self.file_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                self.data["disabled_packs"] = list(loaded.get("disabled_packs", []))
                self.data["questions"] = dict(loaded.get("questions", {}))
                self.data["sessions_completed"] = int(
                    loaded.get("sessions_completed", 0)
                )
        except (OSError, json.JSONDecodeError, ValueError):
            pass

    def save(self) -> None:
        """Persist current progress data to disk."""
        try:
            self.file_path.write_text(
                json.dumps(self.data, indent=2), encoding="utf-8"
            )
        except OSError:
            pass

    def is_pack_enabled(self, pack_id: str) -> bool:
        return pack_id not in self.data["disabled_packs"]

    def set_pack_enabled(self, pack_id: str, enabled: bool) -> None:
        disabled = set(self.data["disabled_packs"])
        if enabled:
            disabled.discard(pack_id)
        else:
            disabled.add(pack_id)
        self.data["disabled_packs"] = sorted(disabled)
        self.save()

    def record_question_result(self, question_id: str, outcome: str) -> None:
        q_stats = self.data["questions"].setdefault(
            question_id, {"correct": 0, "close": 0, "wrong": 0}
        )
        if outcome in (AnswerResult.CORRECT, AnswerResult.CLOSE, AnswerResult.WRONG):
            q_stats[outcome] = int(q_stats.get(outcome, 0)) + 1
        self.save()

    def increment_sessions_completed(self) -> None:
        self.data["sessions_completed"] = int(
            self.data.get("sessions_completed", 0)
        ) + 1
        self.save()

    def get_pack_mastery_percent(self, question_ids: List[str]) -> float:
        """Compute % of questions in a pack whose latest/majority score is mastered."""
        if not question_ids:
            return 0.0
        mastered = 0
        q_map: Dict[str, dict] = self.data["questions"]
        for q_id in question_ids:
            stats = q_map.get(q_id)
            if not stats:
                continue
            if stats.get("correct", 0) > stats.get("wrong", 0):
                mastered += 1
        return round((mastered / len(question_ids)) * 100.0, 0)
