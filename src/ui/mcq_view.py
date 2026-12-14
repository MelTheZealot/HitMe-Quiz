"""Rapid-Fire Mode (Multiple Choice) view with randomized option shuffling."""

import random
import tkinter as tk
from typing import Callable, List

from src.models.base import MultipleChoiceQuestion
from src.models.session_state import AnswerResult
from src.ui.DiagramRenderer import DiagramRenderer, match_diagram_id
from src.ui.theme import Theme, make_button


class MultipleChoiceView(tk.Frame):
    """Four-option multiple choice drill with shuffled options and visual diagrams."""

    def __init__(
        self,
        parent: tk.Widget,
        on_record: Callable[[MultipleChoiceQuestion, str, str], None],
        on_next: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=Theme.BG_DARK)
        self.on_record = on_record
        self.on_next = on_next
        self.question: MultipleChoiceQuestion | None = None
        self.answered = False
        self.option_buttons: List[tk.Button] = []
        self.shuffled_options: List[str] = []
        self.shuffled_correct_index: int = 0

        self._build_ui()

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=Theme.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            header,
            text="RAPID-FIRE MCQ",
            bg=Theme.ACCENT,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(9, bold=True),
            padx=8,
            pady=3,
        ).pack(side=tk.LEFT)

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

        self.options_frame = tk.Frame(self, bg=Theme.BG_DARK)
        self.options_frame.pack(fill=tk.X, pady=(0, 14))

        for idx in range(4):
            btn = tk.Button(
                self.options_frame,
                text="",
                command=lambda i=idx: self.select_option(i),
                bg=Theme.BG_CARD,
                fg=Theme.TEXT_PRIMARY,
                activebackground=Theme.BG_ELEVATED,
                activeforeground=Theme.TEXT_PRIMARY,
                relief=tk.FLAT,
                bd=0,
                highlightthickness=1,
                highlightbackground=Theme.BORDER,
                font=Theme.font(11),
                anchor="w",
                justify=tk.LEFT,
                wraplength=730,
                padx=16,
                pady=12,
                cursor="hand2",
            )
            btn.pack(fill=tk.X, pady=4)
            self.option_buttons.append(btn)

        self.feedback_frame = tk.Frame(
            self,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=14,
        )

        self.result_banner = tk.Label(
            self.feedback_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(11, bold=True),
            anchor="w",
            padx=10,
            pady=5,
        )
        self.result_banner.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            self.feedback_frame,
            text="The Short Answer:",
            bg=Theme.BG_CARD,
            fg=Theme.ACCENT_HOVER,
            font=Theme.font(10, bold=True),
            anchor="w",
        ).pack(fill=tk.X)

        self.explanation_label = tk.Label(
            self.feedback_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(11),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.explanation_label.pack(fill=tk.X, pady=(2, 10))

        self.distractors_label = tk.Label(
            self.feedback_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.distractors_label.pack(fill=tk.X, pady=(0, 10))

        self.diagram_renderer = DiagramRenderer(self.feedback_frame, width=480, height=220)

        self.next_btn = make_button(
            self.feedback_frame,
            text="Hit Me (Next)",
            command=self.on_next,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
        )
        self.next_btn.pack(anchor="e", pady=(8, 0))

    def load_question(self, question: MultipleChoiceQuestion, pack_title: str) -> None:
        self.question = question
        self.answered = False

        indexed = list(enumerate(question.options))
        random.shuffle(indexed)
        self.shuffled_options = [opt for _, opt in indexed]
        self.shuffled_correct_index = next(
            pos
            for pos, (orig_idx, _) in enumerate(indexed)
            if orig_idx == question.correct_index
        )

        tags_str = ", ".join(question.tags) if question.tags else "General"
        self.meta_label.config(
            text=f"{pack_title}  |  {question.difficulty.upper()}  |  {tags_str}"
        )
        self.prompt_label.config(text=question.prompt)

        labels = ["A", "B", "C", "D"]
        for idx, btn in enumerate(self.option_buttons):
            if idx < len(self.shuffled_options):
                btn.config(
                    text=f"[{labels[idx]}]  {self.shuffled_options[idx]}",
                    bg=Theme.BG_CARD,
                    fg=Theme.TEXT_PRIMARY,
                    highlightbackground=Theme.BORDER,
                    state=tk.NORMAL,
                )
                btn.pack(fill=tk.X, pady=4)
            else:
                btn.pack_forget()

        self.diagram_renderer.pack_forget()
        self.feedback_frame.pack_forget()

    def select_option(self, index: int) -> None:
        if self.question is None or self.answered:
            return
        if index < 0 or index >= len(self.shuffled_options):
            return

        self.answered = True
        is_correct = index == self.shuffled_correct_index

        for idx, btn in enumerate(self.option_buttons):
            if idx == self.shuffled_correct_index:
                btn.config(
                    bg=Theme.SUCCESS_BG,
                    fg=Theme.SUCCESS,
                    highlightbackground=Theme.SUCCESS,
                )
            elif idx == index and not is_correct:
                btn.config(
                    bg=Theme.DANGER_BG,
                    fg=Theme.DANGER,
                    highlightbackground=Theme.DANGER,
                )

        if is_correct:
            self.result_banner.config(
                text="Correct!", bg=Theme.SUCCESS_BG, fg=Theme.SUCCESS
            )
            outcome = AnswerResult.CORRECT
        else:
            correct_letter = ["A", "B", "C", "D"][self.shuffled_correct_index]
            self.result_banner.config(
                text=f"Wrong - Correct answer is {correct_letter}",
                bg=Theme.DANGER_BG,
                fg=Theme.DANGER,
            )
            outcome = AnswerResult.WRONG

        self.explanation_label.config(text=self.question.explanation)
        if self.question.distractor_notes:
            notes = "\n".join(f"- {n}" for n in self.question.distractor_notes)
            self.distractors_label.config(text=f"Why other options fall short:\n{notes}")
        else:
            self.distractors_label.config(text="")

        diagram_id = match_diagram_id(self.question.tags, self.question.prompt)
        if diagram_id and self.diagram_renderer.render(diagram_id):
            self.diagram_renderer.pack(fill=tk.X, pady=(4, 6))
        else:
            self.diagram_renderer.pack_forget()

        self.feedback_frame.pack(fill=tk.BOTH, expand=True)
        self.on_record(self.question, outcome, self.shuffled_options[index])

    def trigger_primary_action(self) -> None:
        if self.answered:
            self.on_next()
