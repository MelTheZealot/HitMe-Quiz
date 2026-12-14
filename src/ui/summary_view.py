"""End-of-round Summary ("Good Game") view."""

import tkinter as tk
from typing import Callable

from src.models.session_state import AnswerResult, SessionState
from src.ui.theme import Theme, make_button


class SummaryView(tk.Frame):
    """Displays session breakdown, per-topic accuracy, and missed items."""

    def __init__(
        self,
        parent: tk.Widget,
        get_pack_title: Callable[[str], str],
        on_play_again: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=Theme.BG_DARK)
        self.get_pack_title = get_pack_title
        self.on_play_again = on_play_again
        self._build_ui()

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=Theme.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 14))

        tk.Label(
            header,
            text="GOOD GAME - SESSION SUMMARY",
            bg=Theme.BG_DARK,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(16, bold=True),
            anchor="w",
        ).pack(side=tk.LEFT)

        make_button(
            header,
            text="Play Again",
            command=self.on_play_again,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
        ).pack(side=tk.RIGHT)

        self.stats_card = tk.Frame(
            self,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=20,
            pady=16,
        )
        self.stats_card.pack(fill=tk.X, pady=(0, 14))

        self.stats_label = tk.Label(
            self.stats_card,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(12, bold=True),
            justify=tk.LEFT,
            anchor="w",
        )
        self.stats_label.pack(fill=tk.X)

        self.pack_card = tk.Frame(
            self,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=20,
            pady=14,
        )
        self.pack_card.pack(fill=tk.X, pady=(0, 14))

        tk.Label(
            self.pack_card,
            text="Topic Breakdown:",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(11, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        self.pack_breakdown_label = tk.Label(
            self.pack_card,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
        )
        self.pack_breakdown_label.pack(fill=tk.X)

        self.missed_card = tk.Frame(
            self,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=20,
            pady=14,
        )
        self.missed_card.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            self.missed_card,
            text="Questions to Review (Wrong / Close):",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(11, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        self.missed_label = tk.Label(
            self.missed_card,
            text="",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(10),
            justify=tk.LEFT,
            anchor="w",
            wraplength=760,
        )
        self.missed_label.pack(fill=tk.X)

    def load_summary(self, session: SessionState) -> None:
        self.stats_label.config(
            text=(
                f"Answered: {session.total_answered}   |   "
                f"Accuracy: {session.accuracy_percent}%   |   "
                f"Best Streak: {session.best_streak}\n"
                f"Correct: {session.correct_count}   |   "
                f"Close: {session.close_count}   |   "
                f"Wrong: {session.wrong_count}"
            )
        )

        if session.pack_stats:
            lines = []
            for pack_id, counts in session.pack_stats.items():
                title = self.get_pack_title(pack_id)
                lines.append(
                    f"- {title}: {counts['correct']} Correct, "
                    f"{counts['close']} Close, {counts['wrong']} Wrong"
                )
            self.pack_breakdown_label.config(text="\n".join(lines))
        else:
            self.pack_breakdown_label.config(text="No questions answered yet.")

        missed = [
            r
            for r in session.records
            if r.outcome in (AnswerResult.WRONG, AnswerResult.CLOSE)
        ]
        if missed:
            seen = set()
            lines = []
            for r in missed:
                if r.question_id in seen:
                    continue
                seen.add(r.question_id)
                tag = r.outcome.upper()
                lines.append(f"[{tag}] {r.prompt_summary}")
            self.missed_label.config(text="\n".join(lines[:15]))
        else:
            self.missed_label.config(text="Clean sweep! No missed questions this round.")
