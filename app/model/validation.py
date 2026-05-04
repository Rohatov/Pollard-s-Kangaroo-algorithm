from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ValidatedInput:
    p: int
    g: int
    h: int
    a: int
    b: int

    @property
    def interval_size(self) -> int:
        return self.b - self.a + 1


def _is_probable_prime(n: int) -> bool:
    if n < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
    for prime in small_primes:
        if n == prime:
            return True
        if n % prime == 0:
            return False

    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2

    for base in (2, 3, 5, 7, 11, 13, 17):
        if base >= n:
            continue
        x = pow(base, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def validate_inputs(
    p_raw: str,
    g_raw: str,
    h_raw: str,
    a_raw: str,
    b_raw: str,
) -> ValidatedInput:
    try:
        p = int(p_raw.strip())
        g = int(g_raw.strip())
        h = int(h_raw.strip())
        a = int(a_raw.strip())
        b = int(b_raw.strip())
    except ValueError as exc:
        raise ValueError("All inputs must be valid integers.") from exc

    if p <= 2:
        raise ValueError("Prime p must be greater than 2.")
    if not _is_probable_prime(p):
        raise ValueError("Prime p failed probabilistic primality testing.")
    if not (1 < g < p) or not (1 < h < p):
        raise ValueError("Generator g and target h must satisfy 1 < value < p.")
    if a < 0 or b < 0:
        raise ValueError("Interval bounds must be non-negative integers.")
    if a >= b:
        raise ValueError("Interval must satisfy a < b.")

    return ValidatedInput(p=p, g=g, h=h, a=a, b=b)
