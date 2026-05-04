from __future__ import annotations

import unittest
from threading import Event

from app.model.pollards_kangaroo import PollardsKangarooSolver
from app.model.validation import validate_inputs


def _silent_log(_: str) -> None:
    return None


def _silent_progress(_: str, __: float) -> None:
    return None


class SolverTests(unittest.TestCase):
    def test_solver_finds_secret_for_report_example(self) -> None:
        params = validate_inputs("23", "5", "8", "1", "10")
        solver = PollardsKangarooSolver(
            params=params,
            stop_event=Event(),
            log=_silent_log,
            progress=_silent_progress,
        )
        result = solver.solve()

        self.assertTrue(result.success)
        self.assertEqual(result.secret, 6)

    def test_validation_accepts_small_safe_case(self) -> None:
        params = validate_inputs("101", "2", "8", "1", "20")
        self.assertEqual(params.interval_size, 20)

    def test_solver_finds_secret_in_interval(self) -> None:
        p = 101
        g = 2
        secret = 17
        h = pow(g, secret, p)
        params = validate_inputs(str(p), str(g), str(h), "1", "30")

        solver = PollardsKangarooSolver(
            params=params,
            stop_event=Event(),
            log=_silent_log,
            progress=_silent_progress,
        )
        result = solver.solve()

        self.assertTrue(result.success)
        self.assertEqual(result.secret, secret)


if __name__ == "__main__":
    unittest.main()
