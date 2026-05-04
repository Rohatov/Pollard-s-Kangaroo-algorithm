from __future__ import annotations

import queue

import customtkinter as ctk
from tkinter import messagebox

from app.controller.worker import SolverWorker, UiEvent
from app.model.pollards_kangaroo import SolverResult
from app.model.validation import validate_inputs
from app.view.main_window import SolverWindow


class AppController:
    def __init__(self) -> None:
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.root = SolverWindow(
            on_start=self.start_solver,
            on_abort=self.abort_solver,
            on_clear=self.clear_fields,
        )
        self._event_queue: queue.Queue[UiEvent] = queue.Queue()
        self._worker = SolverWorker(self._event_queue)
        self._poll_queue()

    def run(self) -> None:
        self.root.mainloop()

    def start_solver(self) -> None:
        if self._worker.running:
            messagebox.showinfo("Solver Busy", "A computation is already running.")
            return

        try:
            params = validate_inputs(
                self.root.prime_entry.get(),
                self.root.generator_entry.get(),
                self.root.target_entry.get(),
                self.root.interval_start_entry.get(),
                self.root.interval_end_entry.get(),
            )
        except ValueError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return

        self.root.prepare_for_run()
        self.root.append_log("Input validation passed. Starting background solver...")
        self._worker.start(params)

    def abort_solver(self) -> None:
        if self._worker.running:
            self._worker.stop()
            self.root.append_log("Abort requested. Waiting for worker thread to stop...")

    def clear_fields(self) -> None:
        if self._worker.running:
            messagebox.showwarning("Solver Running", "Stop the active computation before clearing the form.")
            return
        self.root.clear_all()

    def _poll_queue(self) -> None:
        try:
            while True:
                event = self._event_queue.get_nowait()
                self._handle_event(event)
        except queue.Empty:
            pass
        self.root.after(100, self._poll_queue)

    def _handle_event(self, event: UiEvent) -> None:
        if event.kind == "log":
            self.root.append_log(str(event.payload))
            return

        if event.kind == "progress":
            label, value = event.payload
            self.root.update_progress(label, float(value))
            return

        if event.kind == "result":
            result = event.payload
            assert isinstance(result, SolverResult)
            self.root.finish_run(result)


def launch_app() -> None:
    AppController().run()
