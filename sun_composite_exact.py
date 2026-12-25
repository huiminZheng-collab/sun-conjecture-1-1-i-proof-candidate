"""Check fixed Sun moduli using exact congruence elimination."""

from argparse import ArgumentParser
from functools import lru_cache
from math import gcd


def bounded(total, caps):
    if not caps:
        if total == 0:
            yield ()
        return
    for first in range(max(0, total - sum(caps[1:])), min(total, caps[0]) + 1):
        for rest in bounded(total - first, caps[1:]):
            yield (first, *rest)


def prime_powers(n):
    prime = 2
    while prime <= n:
        power = 1
        while n % prime == 0:
            n //= prime
            power *= prime
        if power > 1:
            yield prime, power
        prime += 1


def solvable_locally(equations, prime, modulus):
    """Eliminate a unit pivot, or divide an entire nonunit system by prime."""
    if modulus == 1 or not equations:
        return True
    rows = [[value % modulus for value in row] for row in equations]
    while rows:
        pivot = next(
            ((i, j) for i, row in enumerate(rows)
             for j, value in enumerate(row[:-1]) if value % prime),
            None,
        )
        if pivot is None:
            if any(row[-1] % prime for row in rows):
                return False
            return solvable_locally(
                [[value // prime for value in row] for row in rows],
                prime,
                modulus // prime,
            )
        index, column = pivot
        row = rows.pop(index)
        inverse = pow(row[column], -1, modulus)
        reduced = []
        for other in rows:
            factor = other[column] * inverse
            new_row = [
                (value - factor * coefficient) % modulus
                for j, (value, coefficient) in enumerate(zip(other, row))
                if j != column
            ]
            if any(new_row):
                reduced.append(new_row)
        rows = reduced
    return True


@lru_cache(maxsize=2048)
def zero_compositions(n, size, residues, caps):
    """Return feasible tails indexed by target, caching shared suffixes."""
    by_target = [[] for _ in range(n)]
    if not caps:
        if size == 0:
            by_target[0].append(((), 0))
        return by_target
    for x in range(max(0, size - sum(caps[1:])), min(size, caps[0]) + 1):
        shift = x * residues[0]
        tails = zero_compositions(n, size - x, residues[1:], caps[1:])
        for target, group in enumerate(tails):
            if group:
                by_target[(target + shift) % n].extend(
                    ((x, *tail), total + shift) for tail, total in group
                )
    return by_target


def composition_system(n, counts):
    residues = [i for i in range(1, n) if counts[i - 1]]
    caps = [counts[i - 1] for i in residues]
    compositions = []
    for size in (n, n + 1):
        for x in range(max(0, size - sum(caps[1:])), min(size, caps[0]) + 1):
            shift = x * residues[0]
            tails = zero_compositions(n, size - x, tuple(residues[1:]), tuple(caps[1:]))
            for tail, total in tails[-shift % n]:
                compositions.append(((x, *tail), -(total + shift) // n))
    # Swap a chosen and an unchosen position if a class is partially used.
    # In a bad lift this makes its individual lift parameters equal.
    partial = [any(0 < t[j] < cap for t, _ in compositions)
               for j, cap in enumerate(caps)]
    # In a class which is always empty or full, use its sum of lift parameters.
    return [
        tuple(x if partial[j] else int(x > 0) for j, x in enumerate(t)) + (rhs,)
        for t, rhs in compositions
    ]


def scan(n):
    factors = tuple(prime_powers(n))
    examined = 0
    for counts in bounded(2 * n - 1, (n - 1,) * (n - 1)):
        # Multiplying all entries by a unit preserves good and bad lifts.
        if any(
            tuple(counts[(unit * r) % n - 1] for r in range(1, n)) < counts
            for unit in range(2, n) if gcd(unit, n) == 1
        ):
            continue
        equations = composition_system(n, counts)
        examined += 1
        # An inconsistent prefix is already sufficient to reject a profile.
        stop = 2 * len(equations[0])
        if len(equations) > stop and any(
            not solvable_locally(equations[:stop], prime, modulus)
            for prime, modulus in factors
        ):
            continue
        if all(solvable_locally(equations, prime, modulus) for prime, modulus in factors):
            return examined, counts
    return examined, None


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("moduli", nargs="+", type=int)
    for modulus in cli.parse_args().moduli:
        examined, survivor = scan(modulus)
        print(f"n={modulus}: {examined} orbit representatives; feasible bad lift: {survivor}",
              flush=True)
