"""Central quiz session coordinator."""

from typing import Dict, List

from src.engine.evaluator import EvaluationResult, LocalAnswerEvaluator
from src.engine.pack_loader import PackLoader
from src.engine.progress_store import ProgressStore
from src.engine.retry_queue import RetryQueue
from src.models.base import Question
from src.models.session_state import SessionState
from src.models.topic_pack import TopicPack


class QuizManager:
    """Coordinates topic packs, session state, retry queue, and evaluation."""

    def __init__(
        self,
        pack_loader: PackLoader | None = None,
        progress_store: ProgressStore | None = None,
        evaluator: LocalAnswerEvaluator | None = None,
    ) -> None:
        self.pack_loader = pack_loader or PackLoader()
        self.progress_store = progress_store or ProgressStore()
        self.evaluator = evaluator or LocalAnswerEvaluator()
        self.retry_queue = RetryQueue()
        self.packs: List[TopicPack] = self.pack_loader.load_all_packs()
        self._pack_lookup: Dict[str, TopicPack] = {p.pack_id: p for p in self.packs}
        self.session = SessionState()
        self.current_question: Question | None = None

        if not self.progress_store.has_saved_file:
            self.progress_store.data["disabled_packs"] = sorted(
                p.pack_id for p in self.packs if not p.default_enabled
            )

        for pack in self.packs:
            pack.enabled = self.progress_store.is_pack_enabled(pack.pack_id)

    def get_pack_title(self, pack_id: str) -> str:
        pack = self._pack_lookup.get(pack_id)
        return pack.title if pack else pack_id

    def set_pack_enabled(self, pack_id: str, enabled: bool) -> None:
        pack = self._pack_lookup.get(pack_id)
        if pack:
            pack.enabled = enabled
        self.progress_store.set_pack_enabled(pack_id, enabled)

    def get_pack_mastery(self, pack_id: str) -> float:
        pack = self._pack_lookup.get(pack_id)
        if not pack:
            return 0.0
        return self.progress_store.get_pack_mastery_percent(
            [q.id for q in pack.questions]
        )

    def start_session(self, mode: str) -> int:
        """Start a new quiz round for the selected mode and enabled packs."""
        self.session = SessionState(mode=mode, is_session_active=False)
        self.current_question = None

        selected_questions: List[Question] = []
        for pack in self.packs:
            if not pack.enabled:
                continue
            for q in pack.questions:
                if mode == "mixed" or q.q_type == mode:
                    selected_questions.append(q)

        self.retry_queue.load(selected_questions, shuffle=True)
        if selected_questions:
            self.session.is_session_active = True
        return len(selected_questions)

    def build_exam_sheet(self) -> List[tuple[str, List[tuple[Question, int]]]]:
        """Build a multi-section exam paper strictly from enabled packs."""
        import random

        self.session = SessionState(mode="scenario", is_session_active=False)
        self.current_question = None

        hit_me_easy: List[Question] = []
        hit_me_med: List[Question] = []
        scenarios: List[Question] = []

        for pack in self.packs:
            if not pack.enabled:
                continue
            for q in pack.questions:
                if q.q_type == "hit_me":
                    if q.difficulty == "easy":
                        hit_me_easy.append(q)
                    else:
                        hit_me_med.append(q)
                elif q.q_type == "scenario":
                    scenarios.append(q)

        random.shuffle(hit_me_easy)
        random.shuffle(hit_me_med)
        random.shuffle(scenarios)

        sec_a = [(q, 2) for q in hit_me_easy[:4]]
        sec_b_pool = hit_me_med + hit_me_easy[4:]
        sec_b = [(q, 3) for q in sec_b_pool[:3]]
        sec_c = [
            (q, max(len(getattr(q, "rubric_items", [])), 3))
            for q in scenarios[:3]
        ]

        sections: List[tuple[str, List[tuple[Question, int]]]] = []
        if sec_a:
            sections.append(("Section A: Quick-Fire Terms & Distinctions", sec_a))
        if sec_b:
            sections.append(("Section B: Short Answer & Trade-Offs", sec_b))
        if sec_c:
            sections.append(("Section C: Troubleshooting & System Design Scenarios", sec_c))

        if sections:
            self.session.is_session_active = True
        return sections

    def next_question(self) -> Question | None:
        """Pull the next question from the retry queue."""
        self.current_question = self.retry_queue.pop_next()
        return self.current_question

    def evaluate_hit_me(self, user_text: str) -> EvaluationResult | None:
        """Run local concept matcher for the active HitMeQuestion."""
        if self.current_question is None or self.current_question.q_type != "hit_me":
            return None
        return self.evaluator.evaluate(
            user_text=user_text,
            key_concepts=self.current_question.key_concepts,  # type: ignore[attr-defined]
        )

    def record_outcome(
        self, question: Question, outcome: str, user_input: str = ""
    ) -> None:
        """Record the player's outcome in session state, retry queue, and disk."""
        self.session.record_outcome(
            question_id=question.id,
            pack_id=question.pack_id,
            q_type=question.q_type,
            prompt_summary=question.get_summary_text(),
            outcome=outcome,
            user_input=user_input,
        )
        self.retry_queue.schedule_outcome(question, outcome)
        self.progress_store.record_question_result(question.id, outcome)

    def end_session(self) -> SessionState:
        """Finalize the current round and return the session summary."""
        self.session.is_session_active = False
        if self.session.total_answered > 0:
            self.progress_store.increment_sessions_completed()
        return self.session
