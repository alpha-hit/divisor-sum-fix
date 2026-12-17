"""Deterministic divisor-sum solver for up to 128 integers below 2^62.

Candidate approaches considered in-session:
  A) Trial division by every prime up to 10^6, then Pollard rho.
     Rejected: a Python-level loop over ~78k primes per input is far
     slower than letting C-implemented gcd screen small factors in bulk.
  B) Primorial-GCD batch screen (primes <= 1000 grouped into chunk
     products), deterministic Miller-Rabin for < 2^64, perfect-power
     shortcut, then Pollard-Brent with a fixed polynomial sequence.
     CHOSEN: gcd/pow run in C, rho only sees numbers whose prime
     factors all exceed 1000, and every choice is fixed in advance.
  C) Pollard rho alone with no small-factor screen.
     Rejected: composites with a tiny factor still burn rho iterations,
     and prime powers are needlessly slow without the power shortcut.

Determinism: no randomness, no wall clock, no network, no hash-order
dependence.  Miller-Rabin uses the fixed base set proven for < 2^64;
Pollard-Brent tries c = 1, 2, 3, ... with fixed start values; input
files are processed in sorted name order; factors are sorted before
the sigma product.  Two runs on the same input are byte-identical.
"""
import os
import sys
from math import gcd, isqrt

# Deterministic Miller-Rabin bases for n < 2^64 (well-known set).
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _primes(limit=1000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i in range(limit + 1) if sieve[i]]


_PRIMES = _primes()


def _chunks():
    """Products of the small primes, grouped to ~2048 bits each."""
    out, acc = [], 1
    for p in _PRIMES:
        acc *= p
        if acc.bit_length() > 2048:
            out.append(acc)
            acc = 1
    if acc > 1:
        out.append(acc)
    return out


_CHUNKS = _chunks()


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in _BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _brent(n):
    """One nontrivial factor of composite n; fixed c sequence 1,2,..."""
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y, r, q, g = 2, 1, 1, 1
        m = 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = m if r - k > m else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1  # deterministic restart with the next polynomial


def _factor(n, out):
    """Append prime factors (with multiplicity) of n to out."""
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        _factor(root, out)
        _factor(root, out)
        return
    d = _brent(n)
    _factor(d, out)
    _factor(n // d, out)


def sigma(x):
    if x <= 1:
        return x  # sigma(1) = 1; 0 is outside the spec, echoed back
    factors = []
    n = x
    # Bulk-strip every prime factor <= 1000 via chunk gcds.
    for chunk in _CHUNKS:
        if n == 1:
            break
        if gcd(n, chunk) > 1:
            for p in _PRIMES:
                if p * p > n:
                    break
                while n % p == 0:
                    factors.append(p)
                    n //= p
            # chunk gcd > 1 guarantees progress was possible; the loop
            # above may also have removed factors from later chunks.
    if n > 1:
        _factor(n, factors)
    factors.sort()
    result, i = 1, 0
    while i < len(factors):
        p, e = factors[i], 0
        while i < len(factors) and factors[i] == p:
            i += 1
            e += 1
        result *= (p ** (e + 1) - 1) // (p - 1)
    return result


def solve_text(text):
    nums = [int(t) for t in text.split()]
    if not nums:
        return ""
    count, values = nums[0], nums[1:]
    values = values[:count] if len(values) >= count else values
    return "".join(f"{sigma(v)}\n" for v in values)


def main():
    in_dir, out_dir = "/input", "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name)) as fh:
                answer = solve_text(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(answer)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
