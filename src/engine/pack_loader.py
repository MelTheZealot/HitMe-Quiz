"""Loads modular JSON topic packs from disk or PyInstaller bundle."""

import json
import sys
from pathlib import Path
from typing import List

from src.models.base import (
    HitMeQuestion,
    MultipleChoiceQuestion,
    Question,
    ScenarioQuestion,
)
from src.models.topic_pack import TopicPack


def get_bundled_root() -> Path:
    """Return the root directory for bundled read-only assets."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[2]


def get_writable_root() -> Path:
    """Return the writable directory next to the executable or project root."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


class PackLoader:
    """Discovers and parses JSON topic packs into TopicPack objects."""

    def __init__(self, packs_dir: Path | None = None) -> None:
        self.packs_dir = packs_dir or (get_bundled_root() / "data" / "packs")

    def load_all_packs(self) -> List[TopicPack]:
        """Load and return all valid topic packs sorted by pack order."""
        if not self.packs_dir.exists():
            return []

        packs: List[TopicPack] = []
        for path in sorted(self.packs_dir.glob("*.json")):
            pack = self._load_pack_file(path)
            if pack is not None:
                packs.append(pack)

        packs.sort(key=lambda p: (p.order, p.pack_id))
        return packs

    def _load_pack_file(self, path: Path) -> TopicPack | None:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

        pack_id = str(raw.get("pack_id", path.stem))
        title = str(raw.get("title", pack_id))
        description = str(raw.get("description", ""))
        order = int(raw.get("order", 99))

        questions: List[Question] = []
        for idx, item in enumerate(raw.get("questions", [])):
            question = self._parse_question(pack_id, idx, item)
            if question is not None:
                questions.append(question)

        default_enabled = bool(raw.get("default_enabled", True))
        return TopicPack(
            pack_id=pack_id,
            title=title,
            description=description,
            order=order,
            questions=questions,
            enabled=default_enabled,
            default_enabled=default_enabled,
        )

    @staticmethod
    def _parse_question(pack_id: str, idx: int, item: dict) -> Question | None:
        q_type = str(item.get("type", "")).strip().lower()
        q_id = str(item.get("id", f"{pack_id}_{idx + 1}"))
        prompt = str(item.get("prompt", "")).strip()
        tags = [str(t) for t in item.get("tags", [])]
        difficulty = str(item.get("difficulty", "medium"))

        if not prompt:
            return None

        if q_type == "hit_me":
            return HitMeQuestion(
                question_id=q_id,
                pack_id=pack_id,
                prompt=prompt,
                model_answer=str(item.get("model_answer", "")),
                key_concepts=[str(c) for c in item.get("key_concepts", [])],
                bullet_points=[str(b) for b in item.get("bullet_points", [])],
                tags=tags,
                difficulty=difficulty,
            )

        if q_type == "mcq":
            options = [str(o) for o in item.get("options", [])]
            if len(options) < 2:
                return None
            return MultipleChoiceQuestion(
                question_id=q_id,
                pack_id=pack_id,
                prompt=prompt,
                options=options,
                correct_index=int(item.get("correct_index", 0)),
                explanation=str(item.get("explanation", "")),
                distractor_notes=[str(d) for d in item.get("distractor_notes", [])],
                tags=tags,
                difficulty=difficulty,
            )

        if q_type == "scenario":
            return ScenarioQuestion(
                question_id=q_id,
                pack_id=pack_id,
                prompt=prompt,
                scenario_context=str(item.get("scenario_context", "")),
                parts=[str(p) for p in item.get("parts", [])],
                rubric_items=[str(r) for r in item.get("rubric_items", [])],
                model_solution=str(item.get("model_solution", "")),
                tags=tags,
                difficulty=difficulty,
            )

        return None
