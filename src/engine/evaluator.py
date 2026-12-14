"""Local offline keyword and concept matcher for Hit Me free-response answers."""

import re
from dataclasses import dataclass
from typing import List

from src.models.session_state import AnswerResult


@dataclass
class EvaluationResult:
    """Result of evaluating a free-response answer against key concepts."""

    suggested_outcome: str
    matched_concepts: List[str]
    missed_concepts: List[str]
    match_ratio: float


class LocalAnswerEvaluator:
    """Evaluates user free-response text against expected key concepts locally."""

    @staticmethod
    def _normalize(text: str) -> str:
        lowered = text.lower()
        cleaned = re.sub(r"[^a-z0-9\s/-]", " ", lowered)
        return re.sub(r"\s+", " ", cleaned).strip()

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        tokens = set(re.findall(r"[a-z0-9]+", text.lower()))
        expanded = set(tokens)
        for tok in tokens:
            if len(tok) > 4 and tok.endswith("s"):
                expanded.add(tok[:-1])
            if len(tok) > 5 and tok.endswith("ing"):
                expanded.add(tok[:-3])
            if len(tok) > 4 and tok.endswith("ed"):
                expanded.add(tok[:-2])
        return expanded

    def _concept_matches(self, concept: str, norm_text: str, tokens: set[str]) -> bool:
        alternatives = [alt.strip() for alt in concept.split("|") if alt.strip()]
        for alt in alternatives:
            norm_alt = self._normalize(alt)
            if not norm_alt:
                continue
            if norm_alt in norm_text:
                return True
            alt_tokens = self._tokenize(norm_alt)
            if alt_tokens and alt_tokens.issubset(tokens):
                return True
        return False

    def evaluate(self, user_text: str, key_concepts: List[str]) -> EvaluationResult:
        """Compare user text against key_concepts and suggest Correct/Close/Wrong."""
        if not key_concepts:
            has_text = bool(user_text.strip())
            return EvaluationResult(
                suggested_outcome=AnswerResult.CLOSE if has_text else AnswerResult.WRONG,
                matched_concepts=[],
                missed_concepts=[],
                match_ratio=0.5 if has_text else 0.0,
            )

        norm_text = self._normalize(user_text)
        if not norm_text:
            return EvaluationResult(
                suggested_outcome=AnswerResult.WRONG,
                matched_concepts=[],
                missed_concepts=[c.split("|")[0].strip() for c in key_concepts],
                match_ratio=0.0,
            )

        tokens = self._tokenize(norm_text)
        matched: List[str] = []
        missed: List[str] = []

        for concept in key_concepts:
            display_label = concept.split("|")[0].strip()
            if self._concept_matches(concept, norm_text, tokens):
                matched.append(display_label)
            else:
                missed.append(display_label)

        ratio = len(matched) / len(key_concepts)
        if ratio >= 0.65:
            outcome = AnswerResult.CORRECT
        elif ratio >= 0.30:
            outcome = AnswerResult.CLOSE
        else:
            outcome = AnswerResult.WRONG

        return EvaluationResult(
            suggested_outcome=outcome,
            matched_concepts=matched,
            missed_concepts=missed,
            match_ratio=round(ratio, 2),
        )
