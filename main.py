#!/usr/bin/env python3
"""Crack 128 Big Numbers: factor up to 128 integers below 2^62.

Trial division by small primes, deterministic Miller-Rabin for <2^64,
Pollard-Brent rho for the hard remainder. Reads /input/<id>.in (or
$MAKEFUN_INPUT_DIR), writes /output/<id>.out.
"""
import os
from math import gcd
from pathlib import Path
from random import Random

SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
BASES = [2, 325, 9375, 28178, 450775, 9780504, 1795265022]
rng = Random(20261216)  # fixed seed: same run, same splits


def is_prime(n):
    if n < 2:
        return False
    for p in SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    while True:
        y = rng.randrange(1, n)
        c = rng.randrange(1, n)
        m = 128
        g = r = q = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g


def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    d = pollard(n)
    factor(d, out)
    factor(n // d, out)


def factor_line(n):
    out = []
    rest = n
    for p in SMALL:
        while rest % p == 0:
            out.append(p)
            rest //= p
    if rest > 1:
        factor(rest, out)
    out.sort()
    return " ".join(map(str, out))


def main():
    in_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    src = next(in_dir.glob("*.in"))
    numbers = [int(t) for t in src.read_text().split()]
    count, values = numbers[0], numbers[1:1 + numbers[0]]
    assert len(values) == count
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / (src.stem + ".out")
    target.write_text("\n".join(factor_line(v) for v in values) + "\n")
    target.chmod(0o644)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
