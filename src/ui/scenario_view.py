"""Scrollable Exam Scenario Sheet view with per-question answer boxes and grading."""

import tkinter as tk
from dataclasses import dataclass, field
from typing import Callable, List

from src.engine.evaluator import LocalAnswerEvaluator
from src.models.base import HitMeQuestion, Question, ScenarioQuestion
from src.models.session_state import AnswerResult
from src.ui.DiagramRenderer import DiagramRenderer, match_diagram_id
from src.ui.theme import Theme, make_button


@dataclass
class _ExamItemWidget:
    """Tracks UI state for a single question on the scrollable exam sheet."""

    section_name: str
    question: Question
    marks: int
    answer_box: tk.Text
    solution_frame: tk.Frame
    reveal_btn: tk.Button
    rubric_vars: List[tk.BooleanVar] = field(default_factory=list)
    rubric_texts: List[str] = field(default_factory=list)
    revealed: bool = False
    user_touched_rubric: bool = False


class ScenarioView(tk.Frame):
    """Scrollable multi-section mock exam booklet with per-question rubrics and Grade Exam."""

    def __init__(
        self,
        parent: tk.Widget,
        get_pack_title: Callable[[str], str],
        on_record: Callable[[Question, str, str], None],
        on_new_exam: Callable[[], None],
        evaluator: LocalAnswerEvaluator | None = None,
    ) -> None:
        super().__init__(parent, bg=Theme.BG_DARK)
        self.get_pack_title = get_pack_title
        self.on_record = on_record
        self.on_new_exam = on_new_exam
        self.evaluator = evaluator or LocalAnswerEvaluator()
        self.items: List[_ExamItemWidget] = []
        self.graded_recorded = False

        self._build_shell()

    def _build_shell(self) -> None:
        header = tk.Frame(self, bg=Theme.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            header,
            text="EXAM SCENARIO PAPER",
            bg=Theme.WARNING,
            fg=Theme.BG_DARK,
            font=Theme.font(9, bold=True),
            padx=8,
            pady=3,
        ).pack(side=tk.LEFT)

        self.total_marks_label = tk.Label(
            header,
            text="",
            bg=Theme.BG_DARK,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10, bold=True),
        )
        self.total_marks_label.pack(side=tk.LEFT, padx=(12, 0))

        make_button(
            header,
            text="New Exam",
            command=self.on_new_exam,
            bg=Theme.BG_ELEVATED,
            active_bg=Theme.ACCENT,
        ).pack(side=tk.RIGHT)

        make_button(
            header,
            text="Grade Exam",
            command=self.grade_exam,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
        ).pack(side=tk.RIGHT, padx=(0, 8))

        self.score_banner = tk.Frame(
            self,
            bg=Theme.SUCCESS_BG,
            highlightbackground=Theme.SUCCESS,
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        self.score_title_label = tk.Label(
            self.score_banner,
            text="",
            bg=Theme.SUCCESS_BG,
            fg=Theme.SUCCESS,
            font=Theme.font(14, bold=True),
            anchor="w",
        )
        self.score_title_label.pack(fill=tk.X)

        self.score_breakdown_label = tk.Label(
            self.score_banner,
            text="",
            bg=Theme.SUCCESS_BG,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
        )
        self.score_breakdown_label.pack(fill=tk.X, pady=(4, 0))

        self.sheet_container = tk.Frame(self, bg=Theme.BG_DARK)
        self.sheet_container.pack(fill=tk.BOTH, expand=True)

        bottom_bar = tk.Frame(self, bg=Theme.BG_DARK, pady=14)
        bottom_bar.pack(fill=tk.X)

        make_button(
            bottom_bar,
            text="Grade Exam",
            command=self.grade_exam,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
            font_size=11,
            pady=10,
        ).pack(side=tk.LEFT, padx=(0, 10))

        make_button(
            bottom_bar,
            text="New Exam",
            command=self.on_new_exam,
            bg=Theme.BG_ELEVATED,
            active_bg=Theme.ACCENT,
            font_size=11,
            pady=10,
        ).pack(side=tk.LEFT)

    def load_exam(self, sections: List[tuple[str, List[tuple[Question, int]]]]) -> None:
        """Clear previous exam widgets and render a fresh multi-section exam sheet."""
        for child in self.sheet_container.winfo_children():
            child.destroy()
        self.items.clear()
        self.graded_recorded = False
        self.score_banner.pack_forget()

        total_marks = sum(m for _, qlist in sections for _, m in qlist)
        total_qs = sum(len(qlist) for _, qlist in sections)
        self.total_marks_label.config(
            text=f"{total_qs} Questions  |  {total_marks} Total Marks"
        )

        q_num = 1
        for sec_name, qlist in sections:
            sec_hdr = tk.Label(
                self.sheet_container,
                text=sec_name.upper(),
                bg=Theme.BG_DARK,
                fg=Theme.ACCENT_HOVER,
                font=Theme.font(11, bold=True),
                anchor="w",
                pady=6,
            )
            sec_hdr.pack(fill=tk.X, pady=(10, 4))

            for question, marks in qlist:
                self._render_question_card(sec_name, q_num, question, marks)
                q_num += 1

    def _build_rubric_points(self, question: Question, marks: int) -> tuple[List[str], str]:
        if isinstance(question, ScenarioQuestion):
            points = list(question.rubric_items)
            solution = question.model_solution
        elif isinstance(question, HitMeQuestion):
            points = list(question.bullet_points)
            if len(points) < marks:
                for kc in question.key_concepts:
                    label = f"Includes concept: {kc.split('|')[0].strip()}"
                    if label not in points:
                        points.append(label)
                    if len(points) >= marks:
                        break
            points = points[:marks]
            solution = question.model_answer
        else:
            points = ["Demonstrates clear understanding of the core concept."] * marks
            solution = ""

        while len(points) < marks:
            points.append("Clear, accurate reasoning and justification.")
        return points[:marks], solution

    def _render_question_card(
        self, sec_name: str, q_num: int, question: Question, marks: int
    ) -> None:
        card = tk.Frame(
            self.sheet_container,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=14,
        )
        card.pack(fill=tk.X, pady=(0, 12))

        pack_title = self.get_pack_title(question.pack_id)
        tk.Label(
            card,
            text=f"Q{q_num}.  [{marks} marks]  ({pack_title})",
            bg=Theme.BG_CARD,
            fg=Theme.WARNING,
            font=Theme.font(10, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 4))

        tk.Label(
            card,
            text=question.prompt,
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(12, bold=True),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        ).pack(fill=tk.X, pady=(0, 6))

        if isinstance(question, ScenarioQuestion):
            if question.scenario_context:
                tk.Label(
                    card,
                    text=question.scenario_context,
                    bg=Theme.BG_CARD,
                    fg=Theme.TEXT_SECONDARY,
                    font=Theme.font(10),
                    justify=tk.LEFT,
                    anchor="w",
                    wraplength=760,
                ).pack(fill=tk.X, pady=(0, 6))
            if question.parts:
                parts_txt = "\n".join(
                    f"  {idx + 1}. {part}" for idx, part in enumerate(question.parts)
                )
                tk.Label(
                    card,
                    text=parts_txt,
                    bg=Theme.BG_CARD,
                    fg=Theme.TEXT_PRIMARY,
                    font=Theme.font(10),
                    justify=tk.LEFT,
                    anchor="w",
                    wraplength=760,
                ).pack(fill=tk.X, pady=(0, 8))

        answer_box = tk.Text(
            card,
            height=4 if marks <= 3 else 6,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            insertbackground=Theme.TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            font=Theme.font(10),
            wrap=tk.WORD,
            padx=10,
            pady=8,
        )
        answer_box.pack(fill=tk.X, pady=(0, 8))

        sol_frame = tk.Frame(
            card,
            bg=Theme.BG_ELEVATED,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )

        item = _ExamItemWidget(
            section_name=sec_name,
            question=question,
            marks=marks,
            answer_box=answer_box,
            solution_frame=sol_frame,
            reveal_btn=tk.Button(card),  # placeholder overwritten below
        )
        item.reveal_btn.destroy()

        reveal_btn = make_button(
            card,
            text="Reveal Rubric & Solution",
            command=lambda it=item: self._toggle_solution(it),
            bg=Theme.BG_ELEVATED,
            active_bg=Theme.ACCENT,
            font_size=9,
            pady=5,
        )
        reveal_btn.pack(anchor="w")
        item.reveal_btn = reveal_btn

        rubric_points, solution_text = self._build_rubric_points(question, marks)
        item.rubric_texts = rubric_points

        tk.Label(
            sol_frame,
            text="Rubric Checklist (1 mark each):",
            bg=Theme.BG_ELEVATED,
            fg=Theme.ACCENT_HOVER,
            font=Theme.font(10, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 4))

        for pt in rubric_points:
            var = tk.BooleanVar(value=False)
            item.rubric_vars.append(var)

            def _on_chk(it: _ExamItemWidget = item) -> None:
                it.user_touched_rubric = True
                if self.graded_recorded:
                    self._recompute_score_banner()

            chk = tk.Checkbutton(
                sol_frame,
                text=pt,
                variable=var,
                command=_on_chk,
                bg=Theme.BG_ELEVATED,
                fg=Theme.TEXT_PRIMARY,
                selectcolor=Theme.BG_INPUT,
                activebackground=Theme.BG_ELEVATED,
                activeforeground=Theme.TEXT_PRIMARY,
                font=Theme.font(10),
                anchor="w",
                justify=tk.LEFT,
                wraplength=730,
            )
            chk.pack(fill=tk.X, pady=2)

        tk.Label(
            sol_frame,
            text="Model Answer:",
            bg=Theme.BG_ELEVATED,
            fg=Theme.SUCCESS,
            font=Theme.font(10, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(8, 2))

        tk.Label(
            sol_frame,
            text=solution_text,
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
            wraplength=730,
        ).pack(fill=tk.X, pady=(0, 6))

        diagram_id = match_diagram_id(question.tags, question.prompt)
        if diagram_id:
            diag = DiagramRenderer(sol_frame, width=460, height=210)
            if diag.render(diagram_id):
                diag.pack(fill=tk.X, pady=(6, 0))

        self.items.append(item)

    def _toggle_solution(self, item: _ExamItemWidget, force_open: bool = False) -> None:
        if item.revealed and not force_open:
            item.revealed = False
            item.solution_frame.pack_forget()
            item.reveal_btn.config(text="Reveal Rubric & Solution")
        elif not item.revealed:
            item.revealed = True
            item.solution_frame.pack(fill=tk.X, pady=(8, 0))
            item.reveal_btn.config(text="Hide Rubric & Solution")

    def grade_exam(self) -> None:
        """Expand all solutions, auto-suggest hits on untouched rubrics, and score."""
        for item in self.items:
            self._toggle_solution(item, force_open=True)
            if not item.user_touched_rubric:
                user_text = item.answer_box.get("1.0", tk.END).strip()
                if user_text:
                    if isinstance(item.question, HitMeQuestion):
                        res = self.evaluator.evaluate(user_text, item.question.key_concepts)
                        hits = round(res.match_ratio * len(item.rubric_vars))
                        for idx, var in enumerate(item.rubric_vars):
                            var.set(idx < hits)
                    elif isinstance(item.question, ScenarioQuestion):
                        for idx, (var, r_txt) in enumerate(
                            zip(item.rubric_vars, item.rubric_texts)
                        ):
                            words = [
                                w.strip(".,():")
                                for w in r_txt.lower().split()
                                if len(w.strip(".,():")) > 4
                            ]
                            if words:
                                res = self.evaluator.evaluate(user_text, words[:4])
                                var.set(res.match_ratio >= 0.35)

        self._recompute_score_banner()
        self.score_banner.pack(fill=tk.X, pady=(0, 12), before=self.sheet_container)

        if not self.graded_recorded:
            self.graded_recorded = True
            for item in self.items:
                earned = sum(1 for v in item.rubric_vars if v.get())
                ratio = earned / item.marks if item.marks else 0.0
                if ratio >= 0.7:
                    outcome = AnswerResult.CORRECT
                elif ratio >= 0.35:
                    outcome = AnswerResult.CLOSE
                else:
                    outcome = AnswerResult.WRONG
                user_text = item.answer_box.get("1.0", tk.END).strip()
                self.on_record(item.question, outcome, user_text)

    def _recompute_score_banner(self) -> None:
        total_earned = 0
        total_max = 0
        sec_totals: dict[str, list[int]] = {}

        for item in self.items:
            earned = sum(1 for v in item.rubric_vars if v.get())
            total_earned += earned
            total_max += item.marks
            pair = sec_totals.setdefault(item.section_name, [0, 0])
            pair[0] += earned
            pair[1] += item.marks

        pct = round((total_earned / total_max) * 100.0, 1) if total_max else 0.0
        self.score_title_label.config(
            text=f"Score: {total_earned} / {total_max} ({pct}%)"
        )
        breakdown = "   |   ".join(
            f"{sec.split(':')[0]}: {vals[0]}/{vals[1]}"
            for sec, vals in sec_totals.items()
        )
        self.score_breakdown_label.config(text=breakdown)

    def trigger_primary_action(self) -> None:
        self.grade_exam()
