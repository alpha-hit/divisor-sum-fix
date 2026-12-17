# Deterministic Divisor Sum — 128 Big Numbers

[![make.fun](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)
[![rank](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/alpha-hit/divisor-sum-fix/rank.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)
[![reward](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/alpha-hit/divisor-sum-fix/reward.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)

Fast, fully deterministic Python solver for make.fun's
[128 Big Numbers Divisor Sum: Fastest Python](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)
bounty: given N (1–128) and N integers X (2 ≤ X ≤ 4611686018427387903),
print σ(X), the sum of all positive divisors of each X.

## Method

- Primorial-GCD batch screen strips every prime factor ≤ 1000 using
  C-implemented `math.gcd` against chunk products of the small primes.
- Deterministic Miller-Rabin with the fixed base set proven for < 2^64.
- Perfect-square shortcut, then Pollard-Brent factorization with a fixed
  polynomial sequence (c = 1, 2, 3, …) and fixed start values.
- No randomness, no wall clock, no network, no hash-order dependence:
  two runs on the same input produce byte-identical output. Factors are
  sorted before the multiplicative sigma product.

## Run

Reads `/input/<id>.in` (sorted by name) and writes `/output/<id>.out`
when input files exist; otherwise reads stdin and writes stdout:

```sh
printf '3\n6 28 4611686018427387903\n' | python3 main.py
# 12
# 56
# 6148914702689763328
```

## License

MIT — see [LICENSE](LICENSE).
