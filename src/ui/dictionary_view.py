"""Searchable Dictionary modal with plain-English breakdowns and diagrams."""

import json
import tkinter as tk
from typing import List

from src.engine.pack_loader import get_bundled_root
from src.ui.DiagramRenderer import DiagramRenderer
from src.ui.theme import Theme


class DictionaryModal(tk.Toplevel):
    """Searchable study dictionary popup loaded from data/dictionary.json."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent)
        self.title("HitMe Quiz - Study Dictionary")
        self.geometry("980x680")
        self.minsize(780, 520)
        self.configure(bg=Theme.BG_DARK)

        self.all_terms: List[dict] = self._load_terms()
        self.filtered_terms: List[dict] = list(self.all_terms)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._apply_filter())

        self._build_ui()
        self._apply_filter()

    @staticmethod
    def _load_terms() -> List[dict]:
        path = get_bundled_root() / "data" / "dictionary.json"
        if not path.exists():
            return []
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            return list(raw.get("terms", []))
        except (OSError, json.JSONDecodeError):
            return []

    def _build_ui(self) -> None:
        top = tk.Frame(self, bg=Theme.BG_SIDEBAR, padx=16, pady=12)
        top.pack(fill=tk.X)

        tk.Label(
            top,
            text="Study Dictionary",
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(14, bold=True),
        ).pack(side=tk.LEFT)

        tk.Label(
            top,
            text="Search:",
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_SECONDARY,
            font=Theme.font(10),
        ).pack(side=tk.LEFT, padx=(22, 6))

        self.search_entry = tk.Entry(
            top,
            textvariable=self.search_var,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            insertbackground=Theme.TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=Theme.BORDER,
            font=Theme.font(11),
            width=36,
        )
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.search_entry.focus_set()

        body = tk.Frame(self, bg=Theme.BG_DARK, padx=14, pady=14)
        body.pack(fill=tk.BOTH, expand=True)

        # Left term list
        left = tk.Frame(body, bg=Theme.BG_SIDEBAR, width=290)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14))
        left.pack_propagate(False)

        list_scroll = tk.Scrollbar(left, orient="vertical")
        self.term_listbox = tk.Listbox(
            left,
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_PRIMARY,
            selectbackground=Theme.ACCENT,
            selectforeground=Theme.TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=Theme.BORDER,
            font=Theme.font(10),
            activestyle="none",
            yscrollcommand=list_scroll.set,
        )
        list_scroll.config(command=self.term_listbox.yview)
        self.term_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        list_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.term_listbox.bind("<<ListboxSelect>>", self._on_select)

        # Right detail card
        right = tk.Frame(
            body,
            bg=Theme.BG_CARD,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=20,
            pady=18,
        )
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.term_title = tk.Label(
            right,
            text="Select a term",
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.font(15, bold=True),
            anchor="w",
            justify=tk.LEFT,
            wraplength=580,
        )
        self.term_title.pack(fill=tk.X, pady=(0, 10))

        self.detail_text = tk.Text(
            right,
            height=11,
            bg=Theme.BG_CARD,
            fg=Theme.TEXT_PRIMARY,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            font=Theme.font(11),
            wrap=tk.WORD,
            spacing1=3,
            spacing2=4,
            spacing3=6,
        )
        self.detail_text.pack(fill=tk.X, pady=(0, 10))
        self.detail_text.tag_configure("heading", foreground=Theme.ACCENT_HOVER, font=Theme.font(11, bold=True))
        self.detail_text.tag_configure("hook", foreground=Theme.SUCCESS, font=Theme.font(11, bold=True))
        self.detail_text.config(state=tk.DISABLED)

        self.diagram_renderer = DiagramRenderer(right, width=480, height=220)

    def _apply_filter(self) -> None:
        query = self.search_var.get().strip().lower()
        self.filtered_terms = []
        self.term_listbox.delete(0, tk.END)

        for entry in self.all_terms:
            haystack = " ".join(
                [
                    entry.get("term", ""),
                    " ".join(entry.get("keywords", [])),
                    entry.get("short_answer", ""),
                ]
            ).lower()
            if not query or query in haystack:
                self.filtered_terms.append(entry)
                self.term_listbox.insert(tk.END, entry.get("term", ""))

        if self.filtered_terms:
            self.term_listbox.selection_set(0)
            self._show_term(self.filtered_terms[0])

    def _on_select(self, _event) -> None:
        sel = self.term_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if 0 <= idx < len(self.filtered_terms):
            self._show_term(self.filtered_terms[idx])

    def _show_term(self, entry: dict) -> None:
        self.term_title.config(text=entry.get("term", ""))

        self.detail_text.config(state=tk.NORMAL)
        self.detail_text.delete("1.0", tk.END)

        self.detail_text.insert(tk.END, "The Short Answer:\n", "heading")
        self.detail_text.insert(tk.END, entry.get("short_answer", "") + "\n\n")

        self.detail_text.insert(tk.END, "How It Actually Works:\n", "heading")
        for bullet in entry.get("how_it_works", []):
            self.detail_text.insert(tk.END, f"- {bullet}\n")
        self.detail_text.insert(tk.END, "\n")

        self.detail_text.insert(tk.END, "Memory Hook: ", "hook")
        self.detail_text.insert(tk.END, entry.get("memory_hook", ""))
        self.detail_text.config(state=tk.DISABLED)

        diagram_id = entry.get("diagram_id")
        if diagram_id and self.diagram_renderer.render(diagram_id):
            self.diagram_renderer.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
        else:
            self.diagram_renderer.pack_forget()
