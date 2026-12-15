"""Main application window for HitMe Quiz."""

import tkinter as tk
import webbrowser
from tkinter import messagebox
from typing import Dict

from src.engine.quiz_manager import QuizManager
from src.engine.UpdateChecker import UpdateCheckResult, check_for_updates_async
from src.models.base import (
    HitMeQuestion,
    MultipleChoiceQuestion,
    Question,
    ScenarioQuestion,
)
from src.ui.dictionary_view import DictionaryModal
from src.ui.hit_me_view import HitMeView
from src.ui.mcq_view import MultipleChoiceView
from src.ui.scenario_view import ScenarioView
from src.ui.summary_view import SummaryView
from src.ui.theme import Theme, make_button
from src.version import APP_VERSION


class AppWindow(tk.Tk):
    """Main desktop GUI window for HitMe Quiz."""

    def __init__(self, manager: QuizManager) -> None:
        super().__init__()
        self.manager = manager
        self.title(f"HitMe Quiz {APP_VERSION} - Study Engine")
        self.geometry("1180x780")
        self.minsize(960, 660)
        self.configure(bg=Theme.BG_DARK)

        self.selected_mode = tk.StringVar(value="hit_me")
        self.active_mode: str = "hit_me"
        self._guard_popup: tk.Toplevel | None = None
        self.pack_vars: Dict[str, tk.BooleanVar] = {}
        self.pack_labels: Dict[str, tk.Checkbutton] = {}
        self.active_view_name = "welcome"

        self._build_layout()
        self._bind_shortcuts()
        self._refresh_topbar()

    def _build_layout(self) -> None:
        # Top bar
        topbar = tk.Frame(
            self,
            bg=Theme.BG_SIDEBAR,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=10,
        )
        topbar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            topbar,
            text=f"HitMe Quiz {APP_VERSION}",
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(15, bold=True),
        ).pack(side=tk.LEFT)

        self.score_label = tk.Label(
            topbar,
            text="",
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10, bold=True),
        )
        self.score_label.pack(side=tk.LEFT, padx=(24, 0))

        self.good_game_btn = make_button(
            topbar,
            text="Good Game",
            command=self._handle_good_game,
            bg=Theme.BG_ELEVATED,
            active_bg=Theme.WARNING,
        )
        self.good_game_btn.pack(side=tk.RIGHT)

        self.dictionary_btn = make_button(
            topbar,
            text="Dictionary",
            command=self._open_dictionary,
            bg=Theme.BG_ELEVATED,
            active_bg=Theme.ACCENT,
        )
        self.dictionary_btn.pack(side=tk.RIGHT, padx=(0, 8))

        self.update_btn = make_button(
            topbar,
            text="Check for Updates",
            command=self._handle_check_updates,
            bg=Theme.BG_ELEVATED,
            active_bg=Theme.ACCENT,
        )
        self.update_btn.pack(side=tk.RIGHT, padx=(0, 8))

        # Body split: sidebar + main content
        body = tk.Frame(self, bg=Theme.BG_DARK)
        body.pack(fill=tk.BOTH, expand=True)

        sidebar = tk.Frame(
            body,
            bg=Theme.BG_SIDEBAR,
            width=300,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=14,
            pady=14,
        )
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="GAME MODE",
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_MUTED,
            font=Theme.font(9, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        modes = [
            ("Hit Me (Active Recall)", "hit_me"),
            ("Rapid-Fire (MCQ)", "mcq"),
            ("Exam Scenarios", "scenario"),
            ("Mixed (All Types)", "mixed"),
        ]
        for label, value in modes:
            rb = tk.Radiobutton(
                sidebar,
                text=label,
                variable=self.selected_mode,
                value=value,
                command=self._on_mode_selected,
                bg=Theme.BG_SIDEBAR,
                fg=Theme.TEXT_PRIMARY,
                selectcolor=Theme.BG_INPUT,
                activebackground=Theme.BG_SIDEBAR,
                activeforeground=Theme.TEXT_PRIMARY,
                font=Theme.font(10),
                anchor="w",
            )
            rb.pack(fill=tk.X, pady=2)

        tk.Frame(sidebar, bg=Theme.BORDER, height=1).pack(fill=tk.X, pady=12)

        pack_hdr = tk.Frame(sidebar, bg=Theme.BG_SIDEBAR)
        pack_hdr.pack(fill=tk.X, pady=(0, 6))

        tk.Label(
            pack_hdr,
            text="TOPIC PACKS",
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_MUTED,
            font=Theme.font(9, bold=True),
        ).pack(side=tk.LEFT)

        make_button(
            pack_hdr,
            text="All",
            command=lambda: self._toggle_all_packs(True),
            padx=6,
            pady=2,
            font_size=8,
        ).pack(side=tk.RIGHT, padx=(4, 0))

        make_button(
            pack_hdr,
            text="None",
            command=lambda: self._toggle_all_packs(False),
            padx=6,
            pady=2,
            font_size=8,
        ).pack(side=tk.RIGHT)

        # Scrollable topic list
        pack_canvas = tk.Canvas(
            sidebar, bg=Theme.BG_SIDEBAR, highlightthickness=0, bd=0
        )
        pack_scroll = tk.Scrollbar(
            sidebar, orient="vertical", command=pack_canvas.yview
        )
        self.pack_list_frame = tk.Frame(pack_canvas, bg=Theme.BG_SIDEBAR)
        self.pack_list_frame.bind(
            "<Configure>",
            lambda e: pack_canvas.configure(scrollregion=pack_canvas.bbox("all")),
        )
        pack_canvas.create_window((0, 0), window=self.pack_list_frame, anchor="nw")
        pack_canvas.configure(yscrollcommand=pack_scroll.set)

        pack_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        pack_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        for pack in self.manager.packs:
            var = tk.BooleanVar(value=pack.enabled)
            self.pack_vars[pack.pack_id] = var
            mastery = int(self.manager.get_pack_mastery(pack.pack_id))
            chk = tk.Checkbutton(
                self.pack_list_frame,
                text=f"{pack.title} ({mastery}%)",
                variable=var,
                command=lambda pid=pack.pack_id, v=var: self._on_pack_toggle(pid, v),
                bg=Theme.BG_SIDEBAR,
                fg=Theme.TEXT_PRIMARY,
                selectcolor=Theme.BG_INPUT,
                activebackground=Theme.BG_SIDEBAR,
                activeforeground=Theme.TEXT_PRIMARY,
                font=Theme.font(9),
                anchor="w",
                wraplength=235,
                justify=tk.LEFT,
            )
            chk.pack(fill=tk.X, pady=2)
            self.pack_labels[pack.pack_id] = chk

        start_bar = tk.Frame(sidebar, bg=Theme.BG_SIDEBAR, pady=8)
        start_bar.pack(side=tk.BOTTOM, fill=tk.X)

        make_button(
            sidebar,
            text="Hit Me! (Start Round)",
            command=self._start_round,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
            font_size=11,
            pady=10,
        ).pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

        # Main scrollable content area
        content_wrapper = tk.Frame(body, bg=Theme.BG_DARK)
        content_wrapper.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.content_canvas = tk.Canvas(
            content_wrapper, bg=Theme.BG_DARK, highlightthickness=0, bd=0
        )
        content_scroll = tk.Scrollbar(
            content_wrapper, orient="vertical", command=self.content_canvas.yview
        )
        self.content_frame = tk.Frame(self.content_canvas, bg=Theme.BG_DARK, padx=26, pady=22)
        self.content_frame.bind(
            "<Configure>",
            lambda e: self.content_canvas.configure(
                scrollregion=self.content_canvas.bbox("all")
            ),
        )
        self.content_window_id = self.content_canvas.create_window(
            (0, 0), window=self.content_frame, anchor="nw"
        )
        self.content_canvas.bind(
            "<Configure>",
            lambda e: self.content_canvas.itemconfig(
                self.content_window_id, width=e.width
            ),
        )
        self.content_canvas.configure(yscrollcommand=content_scroll.set)

        self.content_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        content_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        def _on_mousewheel(event) -> None:
            if event.num == 4:
                self.content_canvas.yview_scroll(-3, "units")
            elif event.num == 5:
                self.content_canvas.yview_scroll(3, "units")
            elif event.delta:
                self.content_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.content_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        self.content_canvas.bind_all("<Button-4>", _on_mousewheel)
        self.content_canvas.bind_all("<Button-5>", _on_mousewheel)

        # Views
        self.welcome_view = self._build_welcome_view()
        self.hit_me_view = HitMeView(
            self.content_frame,
            on_evaluate=self.manager.evaluate_hit_me,
            on_record=self._record_and_refresh,
            on_next=self._load_next_question,
        )
        self.mcq_view = MultipleChoiceView(
            self.content_frame,
            on_record=self._record_and_refresh,
            on_next=self._load_next_question,
        )
        self.scenario_view = ScenarioView(
            self.content_frame,
            get_pack_title=self.manager.get_pack_title,
            on_record=self._record_and_refresh,
            on_new_exam=self._start_round,
            evaluator=self.manager.evaluator,
        )
        self.summary_view = SummaryView(
            self.content_frame,
            get_pack_title=self.manager.get_pack_title,
            on_play_again=self._start_round,
        )

        self._show_view("welcome")

    def _build_welcome_view(self) -> tk.Frame:
        frame = tk.Frame(self.content_frame, bg=Theme.BG_DARK)
        card = tk.Frame(
            frame,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=28,
            pady=28,
        )
        card.pack(fill=tk.X, pady=20)

        tk.Label(
            card,
            text="Welcome to HitMe Quiz",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(18, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 10))

        intro = (
            "1. Choose a Game Mode on the left:\n"
            "   - Hit Me: Active recall free-response with local concept matching.\n"
            "   - Rapid-Fire: Fast 4-option multiple choice drills.\n"
            "   - Exam Scenarios: Multi-part design and troubleshooting with rubrics.\n\n"
            "2. Toggle any Topic Packs you want to study.\n\n"
            "3. Click 'Hit Me! (Start Round)' to begin. Questions marked Wrong or Close\n"
            "   are automatically re-queued so you master weak areas faster.\n\n"
            "Shortcuts: Ctrl+Enter checks/advances; keys 1-4 select MCQ options."
        )
        tk.Label(
            card,
            text=intro,
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(11),
            justify=tk.LEFT,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 18))

        btn_row = tk.Frame(card, bg=Theme.BG_CARD)
        btn_row.pack(anchor="w")

        make_button(
            btn_row,
            text="Hit Me! (Start Round)",
            command=self._start_round,
            bg=Theme.ACCENT,
            active_bg=Theme.ACCENT_HOVER,
            font_size=12,
            pady=10,
        ).pack(side=tk.LEFT, padx=(0, 10))

        make_button(
            btn_row,
            text="Open Dictionary",
            command=self._open_dictionary,
            bg=Theme.BG_ELEVATED,
            active_bg=Theme.ACCENT,
            font_size=12,
            pady=10,
        ).pack(side=tk.LEFT)

        return frame

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-Return>", self._on_primary_shortcut)
        for idx in range(4):
            self.bind(str(idx + 1), lambda e, i=idx: self._on_number_shortcut(e, i))

    def _on_primary_shortcut(self, _event) -> None:
        if self.active_view_name == "hit_me":
            self.hit_me_view.trigger_primary_action()
        elif self.active_view_name == "mcq":
            self.mcq_view.trigger_primary_action()
        elif self.active_view_name == "scenario":
            self.scenario_view.trigger_primary_action()

    def _on_number_shortcut(self, event, index: int) -> None:
        if isinstance(event.widget, tk.Text):
            return
        if self.active_view_name == "mcq":
            self.mcq_view.select_option(index)

    def _on_pack_toggle(self, pack_id: str, var: tk.BooleanVar) -> None:
        self.manager.set_pack_enabled(pack_id, var.get())

    def _toggle_all_packs(self, enabled: bool) -> None:
        for pack_id, var in self.pack_vars.items():
            var.set(enabled)
            self.manager.set_pack_enabled(pack_id, enabled)

    def _show_view(self, name: str) -> None:
        for view in (
            self.welcome_view,
            self.hit_me_view,
            self.mcq_view,
            self.scenario_view,
            self.summary_view,
        ):
            view.pack_forget()

        self.active_view_name = name
        if name == "welcome":
            self.welcome_view.pack(fill=tk.BOTH, expand=True)
        elif name == "hit_me":
            self.hit_me_view.pack(fill=tk.BOTH, expand=True)
        elif name == "mcq":
            self.mcq_view.pack(fill=tk.BOTH, expand=True)
        elif name == "scenario":
            self.scenario_view.pack(fill=tk.BOTH, expand=True)
        elif name == "summary":
            self.summary_view.pack(fill=tk.BOTH, expand=True)

        self.content_canvas.yview_moveto(0)

    def _on_mode_selected(self) -> None:
        chosen = self.selected_mode.get()
        if self.manager.session.is_session_active and chosen != self.active_mode:
            self.selected_mode.set(self.active_mode)
            self._show_mode_guard_popup()
            return
        self.active_mode = chosen

    def _show_mode_guard_popup(self) -> None:
        if self._guard_popup is not None and self._guard_popup.winfo_exists():
            self._guard_popup.lift()
            return

        popup = tk.Toplevel(self)
        self._guard_popup = popup
        popup.overrideredirect(True)
        popup.configure(bg=Theme.BORDER)
        try:
            popup.wm_attributes("-alpha", 0.90)
        except tk.TclError:
            pass

        card = tk.Frame(popup, bg=Theme.BG_ELEVATED, padx=22, pady=18)
        card.pack(padx=2, pady=2)

        msg = (
            "Hit the End Game (Good Game) button first if you want to switch modes,\n"
            "then pick your new game mode and hit Play Again."
        )
        lbl = tk.Label(
            card,
            text=msg,
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(11, bold=True),
            justify=tk.LEFT,
            wraplength=440,
        )
        lbl.pack(fill=tk.X, pady=(0, 8))

        hint = tk.Label(
            card,
            text="(Click anywhere or press Esc to close)",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_MUTED,
            font=Theme.font(9),
        )
        hint.pack(anchor="e")

        popup.update_idletasks()
        pw = popup.winfo_reqwidth()
        ph = popup.winfo_reqheight()
        rx = self.winfo_rootx() + (self.winfo_width() - pw) // 2
        ry = self.winfo_rooty() + (self.winfo_height() - ph) // 2
        popup.geometry(f"+{rx}+{ry}")
        popup.lift()

        binding_ids: list[tuple[str, str]] = []

        def dismiss(_event=None) -> None:
            for seq, bid in binding_ids:
                try:
                    self.unbind(seq, bid)
                except tk.TclError:
                    pass
            binding_ids.clear()
            if popup.winfo_exists():
                popup.destroy()
            if self._guard_popup is popup:
                self._guard_popup = None

        for w in (popup, card, lbl, hint):
            w.bind("<Button-1>", dismiss)
            w.bind("<Escape>", dismiss)

        def attach_global_dismiss() -> None:
            if not popup.winfo_exists():
                return
            b_click = self.bind("<Button-1>", dismiss, add="+")
            b_esc = self.bind("<Escape>", dismiss, add="+")
            binding_ids.append(("<Button-1>", b_click))
            binding_ids.append(("<Escape>", b_esc))

        self.after(60, attach_global_dismiss)

    def _start_round(self) -> None:
        mode = self.selected_mode.get()
        if mode == "scenario":
            sections = self.manager.build_exam_sheet()
            if not sections:
                messagebox.showwarning(
                    "No Questions Available",
                    "Please enable at least one topic pack that contains exam questions.",
                )
                return
            self.active_mode = mode
            self.scenario_view.load_exam(sections)
            self._show_view("scenario")
            self._refresh_topbar()
            return

        count = self.manager.start_session(mode)
        if count == 0:
            messagebox.showwarning(
                "No Questions Available",
                "Please enable at least one topic pack that contains questions for this mode.",
            )
            return
        self.active_mode = mode
        self._refresh_topbar()
        self._load_next_question()

    def _load_next_question(self) -> None:
        question = self.manager.next_question()
        if question is None:
            self._handle_good_game()
            return

        pack_title = self.manager.get_pack_title(question.pack_id)
        if isinstance(question, HitMeQuestion):
            self.hit_me_view.load_question(question, pack_title)
            self._show_view("hit_me")
        elif isinstance(question, MultipleChoiceQuestion):
            self.mcq_view.load_question(question, pack_title)
            self._show_view("mcq")
        elif isinstance(question, ScenarioQuestion):
            self.scenario_view.load_question(question, pack_title)
            self._show_view("scenario")
        self._refresh_topbar()

    def _record_and_refresh(
        self, question: Question, outcome: str, user_input: str
    ) -> None:
        self.manager.record_outcome(question, outcome, user_input)
        self._refresh_topbar()
        self._refresh_pack_mastery(question.pack_id)

    def _refresh_pack_mastery(self, pack_id: str) -> None:
        chk = self.pack_labels.get(pack_id)
        if chk:
            title = self.manager.get_pack_title(pack_id)
            mastery = int(self.manager.get_pack_mastery(pack_id))
            chk.config(text=f"{title} ({mastery}%)")

    def _refresh_topbar(self) -> None:
        s = self.manager.session
        rem = self.manager.retry_queue.remaining_count()
        self.score_label.config(
            text=(
                f"Correct: {s.correct_count}  |  Close: {s.close_count}  |  "
                f"Wrong: {s.wrong_count}  |  Streak: {s.current_streak}  |  "
                f"Queue: {rem}"
            )
        )

    def _handle_good_game(self) -> None:
        session = self.manager.end_session()
        self.summary_view.load_summary(session)
        self._show_view("summary")
        self._refresh_topbar()

    def _open_dictionary(self) -> None:
        modal = DictionaryModal(self)
        modal.transient(self)
        modal.focus_set()

    def _handle_check_updates(self) -> None:
        self.update_btn.config(text="Checking...", state=tk.DISABLED)
        check_for_updates_async(
            current_version=APP_VERSION,
            on_complete=self._on_update_check_done,
            schedule_fn=self.after,
        )

    def _on_update_check_done(self, result: UpdateCheckResult) -> None:
        self.update_btn.config(text="Check for Updates", state=tk.NORMAL)
        self._show_update_popup(result)

    def _show_update_popup(self, result: UpdateCheckResult) -> None:
        popup = tk.Toplevel(self)
        popup.title("Software Update")
        popup.configure(bg=Theme.BG_CARD)
        popup.resizable(False, False)
        popup.transient(self)

        frame = tk.Frame(popup, bg=Theme.BG_CARD, padx=22, pady=18)
        frame.pack(fill=tk.BOTH, expand=True)

        if result.status == "update_available":
            heading = "Update Available"
            color = Theme.SUCCESS
        elif result.status == "up_to_date":
            heading = "Up to Date"
            color = Theme.ACCENT_HOVER
        else:
            heading = "Update Check Failed"
            color = Theme.WARNING

        tk.Label(
            frame,
            text=heading,
            bg=Theme.BG_CARD,
            fg=color,
            font=Theme.font(13, bold=True),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            frame,
            text=result.message,
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(11),
            justify=tk.LEFT,
            anchor="w",
            wraplength=420,
        ).pack(fill=tk.X, pady=(0, 14))

        btn_row = tk.Frame(frame, bg=Theme.BG_CARD)
        btn_row.pack(fill=tk.X)

        if result.status == "update_available" and result.download_url:
            make_button(
                btn_row,
                text="Open Download Page",
                command=lambda: (
                    webbrowser.open(result.download_url),
                    popup.destroy(),
                ),
                bg=Theme.ACCENT,
                active_bg=Theme.ACCENT_HOVER,
            ).pack(side=tk.LEFT, padx=(0, 8))

        make_button(
            btn_row,
            text="Close",
            command=popup.destroy,
            bg=Theme.BG_ELEVATED,
        ).pack(side=tk.RIGHT)

        popup.bind("<Escape>", lambda _e: popup.destroy())
        popup.update_idletasks()
        pw = popup.winfo_reqwidth()
        ph = popup.winfo_reqheight()
        rx = self.winfo_rootx() + (self.winfo_width() - pw) // 2
        ry = self.winfo_rooty() + (self.winfo_height() - ph) // 2
        popup.geometry(f"+{rx}+{ry}")
        popup.focus_set()
