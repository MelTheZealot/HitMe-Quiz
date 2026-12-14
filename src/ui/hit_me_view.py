"""Hit Me Mode (Active Recall / Free-Response) view."""

import tkinter as tk
from typing import Callable

from src.engine.evaluator import EvaluationResult
from src.models.base import HitMeQuestion
from src.models.session_state import AnswerResult
from src.ui.DiagramRenderer import DiagramRenderer, match_diagram_id
from src.ui.theme import Theme, make_button


class HitMeView(tk.Frame):
    """Active recall view with keyword matcher and self-grading buttons."""

    def __init__(
        self,
        parent: tk.Widget,
        on_evaluate: Callable[[str], EvaluationResult | None],
        on_record: Callable[[HitMeQuestion, str, str], None],
        on_next: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=Theme.BG_DARK)
        self.on_evaluate = on_evaluate
        self.on_record = on_record
        self.on_next = on_next
        self.question: HitMeQuestion | None = None
        self.checked = False
        self.graded = False

        self._build_ui()

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=Theme.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 10))

        self.badge_label = tk.Label(
            header,
            text="HIT ME MODE",
            bg=Theme.ACCENT,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(9, bold=True),
            padx=8,
            pady=3,
        )
        self.badge_label.pack(side=tk.LEFT)

        self.meta_label = tk.Label(
            header,
            text="",
            bg=Theme.BG_DARK,
            fg=Theme.TEXT_MUTED,
            font=Theme.font(10),
        )
        self.meta_label.pack(side=tk.LEFT, padx=(10, 0))

        card = tk.Frame(
            self,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=20,
            pady=18,
        )
        card.pack(fill=tk.X, pady=(0, 14))

        self.prompt_label = tk.Label(
            card,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(14, bold=True),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.prompt_label.pack(fill=tk.X)

        input_label = tk.Label(
            self,
            text="Your Answer (type key ideas or leave blank to self-test):",
            bg=Theme.BG_DARK,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10),
            anchor="w",
        )
        input_label.pack(fill=tk.X, pady=(0, 4))

        self.answer_text = tk.Text(
            self,
            height=5,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            insertbackground=Theme.TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            font=Theme.font(11),
            wrap=tk.WORD,
            padx=12,
            pady=10,
        )
        self.answer_text.pack(fill=tk.X, pady=(0, 10))

        controls = tk.Frame(self, bg=Theme.BG_DARK)
        controls.pack(fill=tk.X, pady=(0, 12))

        self.check_btn = make_button(
            controls,
            text="Check Answer",
            command=self._handle_check,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
        )
        self.check_btn.pack(side=tk.LEFT)

        self.hit_me_btn = make_button(
            controls,
            text="Hit Me (Next)",
            command=self._handle_next,
            bg=Theme.BG_ELEVATED,
        )
        self.hit_me_btn.pack(side=tk.RIGHT)

        self.feedback_frame = tk.Frame(
            self,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=14,
        )

        self.suggestion_label = tk.Label(
            self.feedback_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(11, bold=True),
            anchor="w",
            padx=10,
            pady=5,
        )
        self.suggestion_label.pack(fill=tk.X, pady=(0, 8))

        self.concepts_label = tk.Label(
            self.feedback_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_MUTED,
            font=Theme.font(9),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.concepts_label.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            self.feedback_frame,
            text="Model Answer:",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10, bold=True),
            anchor="w",
        ).pack(fill=tk.X)

        self.model_answer_label = tk.Label(
            self.feedback_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(11),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.model_answer_label.pack(fill=tk.X, pady=(4, 8))

        self.bullets_label = tk.Label(
            self.feedback_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.bullets_label.pack(fill=tk.X, pady=(0, 12))

        grade_bar = tk.Frame(self.feedback_frame, bg=Theme.BG_CARD)
        grade_bar.pack(fill=tk.X)

        tk.Label(
            grade_bar,
            text="Confirm your result:",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_MUTED,
            font=Theme.font(10),
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.btn_correct = make_button(
            grade_bar,
            text="Correct",
            command=lambda: self._handle_grade(AnswerResult.CORRECT),
            bg=Theme.SUCCESS_BG,
            fg=Theme.SUCCESS,
            active_bg=Theme.SUCCESS,
        )
        self.btn_correct.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_close = make_button(
            grade_bar,
            text="Close",
            command=lambda: self._handle_grade(AnswerResult.CLOSE),
            bg=Theme.WARNING_BG,
            fg=Theme.WARNING,
            active_bg=Theme.WARNING,
        )
        self.btn_close.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_wrong = make_button(
            grade_bar,
            text="Wrong",
            command=lambda: self._handle_grade(AnswerResult.WRONG),
            bg=Theme.DANGER_BG,
            fg=Theme.DANGER,
            active_bg=Theme.DANGER,
        )
        self.btn_wrong.pack(side=tk.LEFT)

        self.diagram_renderer = DiagramRenderer(self.feedback_frame, width=480, height=220)

    def load_question(self, question: HitMeQuestion, pack_title: str) -> None:
        """Populate view with a new HitMeQuestion."""
        self.question = question
        self.checked = False
        self.graded = False

        tags_str = ", ".join(question.tags) if question.tags else "General"
        self.meta_label.config(
            text=f"{pack_title}  |  {question.difficulty.upper()}  |  {tags_str}"
        )
        self.prompt_label.config(text=question.prompt)

        self.answer_text.config(state=tk.NORMAL)
        self.answer_text.delete("1.0", tk.END)
        self.answer_text.focus_set()

        self.diagram_renderer.pack_forget()
        self.feedback_frame.pack_forget()
        self.check_btn.config(state=tk.NORMAL)
        self.hit_me_btn.config(text="Skip / Hit Me")

    def trigger_primary_action(self) -> None:
        """Handle Enter key shortcut depending on current state."""
        if not self.checked:
            self._handle_check()
        elif self.graded:
            self._handle_next()

    def _handle_check(self) -> None:
        if self.question is None or self.checked:
            return
        self.checked = True
        user_text = self.answer_text.get("1.0", tk.END).strip()
        result = self.on_evaluate(user_text)

        if result is not None:
            pct = int(result.match_ratio * 100)
            if result.suggested_outcome == AnswerResult.CORRECT:
                banner_bg = Theme.SUCCESS_BG
                banner_fg = Theme.SUCCESS
                label_txt = f"Suggested: Correct ({pct}% key concepts matched)"
            elif result.suggested_outcome == AnswerResult.CLOSE:
                banner_bg = Theme.WARNING_BG
                banner_fg = Theme.WARNING
                label_txt = f"Suggested: Close ({pct}% key concepts matched)"
            else:
                banner_bg = Theme.DANGER_BG
                banner_fg = Theme.DANGER
                label_txt = f"Suggested: Wrong ({pct}% key concepts matched)"

            self.suggestion_label.config(
                text=label_txt, bg=banner_bg, fg=banner_fg
            )
            matched = ", ".join(result.matched_concepts) or "None"
            missed = ", ".join(result.missed_concepts) or "None"
            self.concepts_label.config(
                text=f"Matched: {matched}\nMissed: {missed}"
            )

        self.model_answer_label.config(text=self.question.model_answer)
        if self.question.bullet_points:
            bullets = "\n".join(f"- {b}" for b in self.question.bullet_points)
            self.bullets_label.config(text=f"Key Points:\n{bullets}")
        else:
            self.bullets_label.config(text="")

        diagram_id = match_diagram_id(self.question.tags, self.question.prompt)
        if diagram_id and self.diagram_renderer.render(diagram_id):
            self.diagram_renderer.pack(fill=tk.X, pady=(10, 0))
        else:
            self.diagram_renderer.pack_forget()

        self.check_btn.config(state=tk.DISABLED)
        self.feedback_frame.pack(fill=tk.BOTH, expand=True)

    def _handle_grade(self, outcome: str) -> None:
        if self.question is None or self.graded:
            return
        self.graded = True
        user_text = self.answer_text.get("1.0", tk.END).strip()
        self.on_record(self.question, outcome, user_text)
        self.hit_me_btn.config(text="Hit Me (Next)")
        self._handle_next()

    def _handle_next(self) -> None:
        self.on_next()
