"""Exam Scenario Mode (Design & Troubleshooting) view."""

import tkinter as tk
from typing import Callable, List

from src.models.base import ScenarioQuestion
from src.models.session_state import AnswerResult
from src.ui.DiagramRenderer import DiagramRenderer, match_diagram_id
from src.ui.theme import Theme, make_button


class ScenarioView(tk.Frame):
    """Multi-part applied design/troubleshooting view with rubric checklist."""

    def __init__(
        self,
        parent: tk.Widget,
        on_record: Callable[[ScenarioQuestion, str, str], None],
        on_next: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=Theme.BG_DARK)
        self.on_record = on_record
        self.on_next = on_next
        self.question: ScenarioQuestion | None = None
        self.revealed = False
        self.graded = False
        self.rubric_vars: List[tk.BooleanVar] = []

        self._build_ui()

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=Theme.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            header,
            text="EXAM SCENARIO",
            bg=Theme.WARNING,
            fg=Theme.BG_DARK,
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
            pady=16,
        )
        card.pack(fill=tk.X, pady=(0, 12))

        self.prompt_label = tk.Label(
            card,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(13, bold=True),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.prompt_label.pack(fill=tk.X, pady=(0, 8))

        self.context_label = tk.Label(
            card,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.context_label.pack(fill=tk.X, pady=(0, 8))

        self.parts_label = tk.Label(
            card,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.parts_label.pack(fill=tk.X)

        controls = tk.Frame(self, bg=Theme.BG_DARK)
        controls.pack(fill=tk.X, pady=(0, 10))

        self.reveal_btn = make_button(
            controls,
            text="Reveal Rubric & Solution",
            command=self._handle_reveal,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
        )
        self.reveal_btn.pack(side=tk.LEFT)

        self.next_btn = make_button(
            controls,
            text="Skip / Next",
            command=self.on_next,
            bg=Theme.BG_ELEVATED,
        )
        self.next_btn.pack(side=tk.RIGHT)

        self.solution_frame = tk.Frame(
            self,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=14,
        )

        tk.Label(
            self.solution_frame,
            text="Self-Check Rubric (tick each item you covered):",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        self.rubric_container = tk.Frame(self.solution_frame, bg=Theme.BG_CARD)
        self.rubric_container.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            self.solution_frame,
            text="Model Solution:",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10, bold=True),
            anchor="w",
        ).pack(fill=tk.X)

        self.solution_label = tk.Label(
            self.solution_frame,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.solution_label.pack(fill=tk.X, pady=(4, 12))

        grade_bar = tk.Frame(self.solution_frame, bg=Theme.BG_CARD)
        grade_bar.pack(fill=tk.X)

        tk.Label(
            grade_bar,
            text="Record scenario result:",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_MUTED,
            font=Theme.font(10),
        ).pack(side=tk.LEFT, padx=(0, 10))

        make_button(
            grade_bar,
            text="Correct",
            command=lambda: self._handle_grade(AnswerResult.CORRECT),
            bg=Theme.SUCCESS_BG,
            fg=Theme.SUCCESS,
            active_bg=Theme.SUCCESS,
        ).pack(side=tk.LEFT, padx=(0, 8))

        make_button(
            grade_bar,
            text="Close",
            command=lambda: self._handle_grade(AnswerResult.CLOSE),
            bg=Theme.WARNING_BG,
            fg=Theme.WARNING,
            active_bg=Theme.WARNING,
        ).pack(side=tk.LEFT, padx=(0, 8))

        make_button(
            grade_bar,
            text="Wrong",
            command=lambda: self._handle_grade(AnswerResult.WRONG),
            bg=Theme.DANGER_BG,
            fg=Theme.DANGER,
            active_bg=Theme.DANGER,
        ).pack(side=tk.LEFT)

        self.diagram_renderer = DiagramRenderer(self.solution_frame, width=480, height=220)

    def load_question(self, question: ScenarioQuestion, pack_title: str) -> None:
        self.question = question
        self.revealed = False
        self.graded = False

        tags_str = ", ".join(question.tags) if question.tags else "Scenario"
        self.meta_label.config(
            text=f"{pack_title}  |  {question.difficulty.upper()}  |  {tags_str}"
        )
        self.prompt_label.config(text=question.prompt)
        self.context_label.config(text=question.scenario_context)

        if question.parts:
            parts_txt = "\n".join(
                f"{idx + 1}. {part}" for idx, part in enumerate(question.parts)
            )
            self.parts_label.config(text=parts_txt)
        else:
            self.parts_label.config(text="")

        for widget in self.rubric_container.winfo_children():
            widget.destroy()
        self.rubric_vars.clear()

        for item in question.rubric_items:
            var = tk.BooleanVar(value=False)
            self.rubric_vars.append(var)
            chk = tk.Checkbutton(
                self.rubric_container,
                text=item,
                variable=var,
                bg=Theme.BG_CARD,
                fg=Theme.TEXT_PRIMARY,
                selectcolor=Theme.BG_INPUT,
                activebackground=Theme.BG_CARD,
                activeforeground=Theme.TEXT_PRIMARY,
                font=Theme.font(10),
                anchor="w",
                justify=tk.LEFT,
                wraplength=730,
            )
            chk.pack(fill=tk.X, pady=2)

        self.solution_label.config(text=question.model_solution)
        self.diagram_renderer.pack_forget()
        self.solution_frame.pack_forget()
        self.reveal_btn.config(state=tk.NORMAL)
        self.next_btn.config(text="Skip / Next")

    def _handle_reveal(self) -> None:
        if self.question is None or self.revealed:
            return
        self.revealed = True
        diagram_id = match_diagram_id(self.question.tags, self.question.prompt)
        if diagram_id and self.diagram_renderer.render(diagram_id):
            self.diagram_renderer.pack(fill=tk.X, pady=(10, 0))
        else:
            self.diagram_renderer.pack_forget()
        self.reveal_btn.config(state=tk.DISABLED)
        self.solution_frame.pack(fill=tk.BOTH, expand=True)

    def _handle_grade(self, outcome: str) -> None:
        if self.question is None or self.graded:
            return
        self.graded = True
        checked_count = sum(1 for v in self.rubric_vars if v.get())
        total = len(self.rubric_vars)
        self.on_record(
            self.question, outcome, f"Rubric: {checked_count}/{total}"
        )
        self.on_next()

    def trigger_primary_action(self) -> None:
        if not self.revealed:
            self._handle_reveal()
