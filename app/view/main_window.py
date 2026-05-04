from __future__ import annotations

from pathlib import Path

import customtkinter as ctk

from app.model.pollards_kangaroo import SolverResult


class SolverWindow(ctk.CTk):
    def __init__(self, on_start, on_abort, on_clear) -> None:
        super().__init__()
        self.title("Bounded DLP Solver")
        self.geometry("1180x760")
        self.minsize(980, 700)
        icon_path = Path(__file__).resolve().parents[2] / "assets" / "solver.ico"
        if icon_path.exists():
            self.iconbitmap(str(icon_path))

        self._on_start = on_start
        self._on_abort = on_abort
        self._on_clear = on_clear

        self._build_layout()

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, corner_radius=24, width=340)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(18, 10), pady=18)
        self.sidebar.grid_columnconfigure(0, weight=1)

        self.content = ctk.CTkFrame(self, corner_radius=24)
        self.content.grid(row=0, column=1, sticky="nsew", padx=(10, 18), pady=18)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(2, weight=1)

        self._build_input_panel()
        self._build_status_panel()
        self._build_log_panel()

    def _build_input_panel(self) -> None:
        title = ctk.CTkLabel(
            self.sidebar,
            text="Bounded DLP Solver",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        title.grid(row=0, column=0, sticky="w", padx=22, pady=(22, 8))

        subtitle = ctk.CTkLabel(
            self.sidebar,
            text="Pollard's Kangaroo algorithm with a responsive cryptanalysis desktop UI.",
            justify="left",
            wraplength=285,
            text_color=("gray30", "gray75"),
        )
        subtitle.grid(row=1, column=0, sticky="w", padx=22, pady=(0, 22))

        self.prime_entry = self._labeled_entry("Prime (p)", 2)
        self.generator_entry = self._labeled_entry("Generator (g)", 4)
        self.target_entry = self._labeled_entry("Target (h)", 6)
        self.interval_start_entry = self._labeled_entry("Interval Start (a)", 8)
        self.interval_end_entry = self._labeled_entry("Interval End (b)", 10)

        button_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        button_frame.grid(row=12, column=0, sticky="ew", padx=22, pady=(26, 18))
        button_frame.grid_columnconfigure(0, weight=1)

        self.start_button = ctk.CTkButton(button_frame, text="Start Attack", height=42, command=self._on_start)
        self.start_button.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.abort_button = ctk.CTkButton(
            button_frame,
            text="Stop / Abort",
            height=42,
            command=self._on_abort,
            fg_color="#B93838",
            hover_color="#952D2D",
            state="disabled",
        )
        self.abort_button.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        self.clear_button = ctk.CTkButton(
            button_frame,
            text="Clear Fields",
            height=42,
            command=self._on_clear,
            fg_color=("gray78", "gray24"),
            text_color=("gray12", "white"),
            hover_color=("gray70", "gray30"),
        )
        self.clear_button.grid(row=2, column=0, sticky="ew")

    def _build_status_panel(self) -> None:
        header = ctk.CTkLabel(
            self.content,
            text="Monitoring & Output",
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        header.grid(row=0, column=0, sticky="w", padx=24, pady=(24, 10))

        self.status_card = ctk.CTkFrame(self.content, corner_radius=20)
        self.status_card.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 18))
        self.status_card.grid_columnconfigure(0, weight=1)

        self.phase_label = ctk.CTkLabel(
            self.status_card,
            text="Idle",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        self.phase_label.grid(row=0, column=0, sticky="w", padx=20, pady=(18, 8))

        self.progress_bar = ctk.CTkProgressBar(self.status_card, height=16)
        self.progress_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        self.progress_bar.set(0)

        self.result_label = ctk.CTkLabel(
            self.status_card,
            text="Result will appear here.",
            anchor="w",
            justify="left",
            font=ctk.CTkFont(size=16, weight="bold"),
            wraplength=700,
        )
        self.result_label.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 18))

    def _build_log_panel(self) -> None:
        self.log_box = ctk.CTkTextbox(self.content, wrap="word", corner_radius=20)
        self.log_box.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 24))
        self.log_box.insert("1.0", "Execution logs will appear here.\n")
        self.log_box.configure(state="disabled")

    def _labeled_entry(self, text: str, row: int) -> ctk.CTkEntry:
        label = ctk.CTkLabel(self.sidebar, text=text, font=ctk.CTkFont(size=14, weight="bold"))
        label.grid(row=row, column=0, sticky="w", padx=22, pady=(0, 8))
        entry = ctk.CTkEntry(self.sidebar, height=40)
        entry.grid(row=row + 1, column=0, sticky="ew", padx=22, pady=(0, 14))
        return entry

    def prepare_for_run(self) -> None:
        self.phase_label.configure(text="Initializing")
        self.result_label.configure(text="Searching for the bounded discrete logarithm...")
        self.progress_bar.set(0.02)
        self.start_button.configure(state="disabled")
        self.abort_button.configure(state="normal")
        self.clear_button.configure(state="disabled")

    def update_progress(self, phase: str, value: float) -> None:
        self.phase_label.configure(text=phase)
        self.progress_bar.set(max(0.0, min(1.0, value)))

    def append_log(self, message: str) -> None:
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"{message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def finish_run(self, result: SolverResult) -> None:
        self.start_button.configure(state="normal")
        self.abort_button.configure(state="disabled")
        self.clear_button.configure(state="normal")

        if result.success and result.secret is not None:
            text = (
                f"Discrete logarithm x = {result.secret}\n"
                f"Elapsed time: {result.elapsed_seconds:.4f} seconds"
            )
        else:
            text = f"{result.message}\nElapsed time: {result.elapsed_seconds:.4f} seconds"

        self.result_label.configure(text=text)
        self.append_log(result.message)

    def clear_all(self) -> None:
        for entry in (
            self.prime_entry,
            self.generator_entry,
            self.target_entry,
            self.interval_start_entry,
            self.interval_end_entry,
        ):
            entry.delete(0, "end")

        self.phase_label.configure(text="Idle")
        self.progress_bar.set(0)
        self.result_label.configure(text="Result will appear here.")

        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.insert("1.0", "Execution logs will appear here.\n")
        self.log_box.configure(state="disabled")
