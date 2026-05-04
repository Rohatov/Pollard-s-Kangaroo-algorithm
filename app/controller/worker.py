from __future__ import annotations

import queue
import threading
from dataclasses import dataclass
from typing import Any

from app.model.pollards_kangaroo import PollardsKangarooSolver
from app.model.validation import ValidatedInput


@dataclass(slots=True)
class UiEvent:
    kind: str
    payload: Any


class SolverWorker:
    def __init__(self, event_queue: queue.Queue[UiEvent]) -> None:
        self._event_queue = event_queue
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self, params: ValidatedInput) -> None:
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._run_solver, args=(params,), daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()

    def _run_solver(self, params: ValidatedInput) -> None:
        solver = PollardsKangarooSolver(
            params=params,
            stop_event=self._stop_event,
            log=lambda message: self._event_queue.put(UiEvent("log", message)),
            progress=lambda label, value: self._event_queue.put(UiEvent("progress", (label, value))),
        )
        result = solver.solve()
        self._event_queue.put(UiEvent("result", result))
