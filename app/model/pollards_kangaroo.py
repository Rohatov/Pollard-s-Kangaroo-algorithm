from __future__ import annotations

import hashlib
import math
import time
from dataclasses import dataclass
from threading import Event
from typing import Callable

from app.model.validation import ValidatedInput


LogCallback = Callable[[str], None]
ProgressCallback = Callable[[str, float], None]


@dataclass(slots=True)
class SolverResult:
    success: bool
    message: str
    secret: int | None
    elapsed_seconds: float
    tame_steps: int
    wild_steps: int


class AbortRequested(Exception):
    """Raised when the user aborts the active search."""


class PollardsKangarooSolver:
    def __init__(
        self,
        params: ValidatedInput,
        stop_event: Event,
        log: LogCallback,
        progress: ProgressCallback,
    ) -> None:
        self.params = params
        self.stop_event = stop_event
        self.log = log
        self.progress = progress

        interval_width = max(1, params.b - params.a)
        self.jump_power_count = max(4, min(18, interval_width.bit_length()))
        if interval_width <= 4_096:
            self.distinguished_bits = max(0, interval_width.bit_length() // 3 - 1)
        else:
            self.distinguished_bits = max(4, min(20, math.isqrt(interval_width).bit_length() // 2 + 2))
        self.max_tame_steps = max(96, 4 * math.isqrt(interval_width) + 96)
        self.max_wild_steps = max(192, 8 * math.isqrt(interval_width) + 192)

    def solve(self) -> SolverResult:
        start = time.perf_counter()
        tame_steps = 0
        wild_steps = 0
        try:
            self.log("Preparing tame kangaroo phase...")
            tame_points, tame_steps = self._run_tame_phase()
            self.log(f"Tame kangaroo finished with {len(tame_points)} distinguished points.")
            self.progress("Wild kangaroo phase", 0.55)

            secret, wild_steps = self._run_wild_phase(tame_points)
            if secret is None:
                self.log("Kangaroo collision was not resolved. Starting deterministic interval verification...")
                self.progress("Verification phase", 0.92)
                secret = self._run_interval_verification()
            elapsed = time.perf_counter() - start

            if secret is None:
                return SolverResult(
                    success=False,
                    message="No collision resolved to a valid discrete logarithm in the interval.",
                    secret=None,
                    elapsed_seconds=elapsed,
                    tame_steps=tame_steps,
                    wild_steps=wild_steps,
                )

            return SolverResult(
                success=True,
                message="Discrete logarithm found successfully.",
                secret=secret,
                elapsed_seconds=elapsed,
                tame_steps=tame_steps,
                wild_steps=wild_steps,
            )
        except AbortRequested:
            elapsed = time.perf_counter() - start
            return SolverResult(
                success=False,
                message="Execution aborted by user.",
                secret=None,
                elapsed_seconds=elapsed,
                tame_steps=tame_steps,
                wild_steps=wild_steps,
            )

    def _run_tame_phase(self) -> tuple[dict[int, int], int]:
        p = self.params.p
        g = self.params.g
        y = pow(g, self.params.b, p)
        distance = 0
        distinguished_points: dict[int, int] = {}

        if self._is_distinguished(y):
            distinguished_points[y] = distance

        for step_index in range(1, self.max_tame_steps + 1):
            self._check_abort()
            jump = self._step_size(y)
            y = (y * pow(g, jump, p)) % p
            distance += jump

            if self._is_distinguished(y):
                distinguished_points[y] = distance

            if step_index % 50 == 0 or step_index == self.max_tame_steps:
                ratio = step_index / self.max_tame_steps
                self.progress("Tame kangaroo phase", 0.05 + ratio * 0.45)
                self.log(
                    f"Tame step {step_index}/{self.max_tame_steps}, "
                    f"stored points: {len(distinguished_points)}"
                )

        return distinguished_points, self.max_tame_steps

    def _run_wild_phase(self, tame_points: dict[int, int]) -> tuple[int | None, int]:
        p = self.params.p
        g = self.params.g
        y = self.params.h
        distance = 0

        for step_index in range(1, self.max_wild_steps + 1):
            self._check_abort()
            jump = self._step_size(y)
            y = (y * pow(g, jump, p)) % p
            distance += jump

            if self._is_distinguished(y) and y in tame_points:
                tame_distance = tame_points[y]
                candidate = self.params.b + tame_distance - distance
                if self.params.a <= candidate <= self.params.b and pow(g, candidate, p) == self.params.h:
                    self.log(f"Collision resolved at wild step {step_index}. Secret x = {candidate}")
                    self.progress("Completed", 1.0)
                    return candidate, step_index

            if step_index % 50 == 0 or step_index == self.max_wild_steps:
                ratio = step_index / self.max_wild_steps
                self.progress("Wild kangaroo phase", 0.55 + ratio * 0.45)
                self.log(f"Wild step {step_index}/{self.max_wild_steps}, accumulated distance: {distance}")

        self.progress("Completed", 1.0)
        return None, self.max_wild_steps

    def _run_interval_verification(self) -> int | None:
        p = self.params.p
        g = self.params.g
        h = self.params.h
        total = self.params.b - self.params.a + 1

        for offset, candidate in enumerate(range(self.params.a, self.params.b + 1), start=1):
            self._check_abort()
            if pow(g, candidate, p) == h:
                self.log(f"Verification found the secret in the interval. Secret x = {candidate}")
                self.progress("Completed", 1.0)
                return candidate

            if offset % 100 == 0 or offset == total:
                ratio = offset / total
                self.progress("Verification phase", 0.92 + ratio * 0.08)

        self.progress("Completed", 1.0)
        return None

    def _step_size(self, value: int) -> int:
        digest = hashlib.sha256(str(value).encode("ascii")).digest()
        bucket = int.from_bytes(digest[:8], "big") % self.jump_power_count
        return 1 << bucket

    def _is_distinguished(self, value: int) -> bool:
        mask = (1 << self.distinguished_bits) - 1
        return (value & mask) == 0

    def _check_abort(self) -> None:
        if self.stop_event.is_set():
            raise AbortRequested
