"""Futoshiki Blitz: fastest exact solver for a batch of puzzles.

Input (one file): T, then per puzzle "N K", N rows of givens (0 = empty),
then K lines "r1 c1 r2 c2" meaning grid[r1][c1] < grid[r2][c2] (0-indexed).
Output: each solved grid as N lines of space-separated integers.

Method: bitmask domains with constraint propagation (singleton elimination
across row/column peers, inequality bound tightening: a<b drops a-values
>= max(b) and b-values <= min(a)), branching on the smallest domain (MRV).
Reads /input/*.in and writes /output/<id>.out (MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR honoured); with no input files it reads stdin and writes
stdout, which is how the public sample is checked. Deterministic.
"""
import os
import sys


def solve(n, givens, ineq):
    full = (1 << n) - 1
    dom = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append([r * n + k for k in range(n) if k != c] +
                         [k * n + c for k in range(n) if k != r])
    lt = [(a, b) for a, b in ineq]  # dom[a] values all < some dom[b] value

    def propagate(dom):
        changed = True
        while changed:
            changed = False
            for i in range(n * n):
                d = dom[i]
                if d == 0:
                    return None
                if d & (d - 1) == 0:  # singleton: remove from peers
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return None
                            dom[p] &= ~d
                            changed = True
            for a, b in lt:
                da, db = dom[a], dom[b]
                if da == 0 or db == 0:
                    return None
                max_b = db.bit_length()          # largest value in b
                min_a = (da & -da).bit_length()  # smallest value in a
                na = da & ((1 << (max_b - 1)) - 1) if max_b > 1 else 0
                nb = db & ~((1 << min_a) - 1)
                if na == 0 or nb == 0:
                    return None
                if na != da:
                    dom[a] = na
                    changed = True
                if nb != db:
                    dom[b] = nb
                    changed = True
        return dom

    def search(dom):
        dom = propagate(dom)
        if dom is None:
            return None
        # MRV: smallest non-singleton domain
        best, best_bits = -1, n + 1
        for i, d in enumerate(dom):
            bits = bin(d).count("1")
            if 1 < bits < best_bits:
                best, best_bits = i, bits
                if bits == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            got = search(child)
            if got is not None:
                return got
        return None

    solved = search(dom)
    return [d.bit_length() for d in solved]


def run(text):
    nums = iter(text.split())
    t = int(next(nums))
    out = []
    for _ in range(t):
        n = int(next(nums)); k = int(next(nums))
        givens = [int(next(nums)) for _ in range(n * n)]
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = (int(next(nums)) for _ in range(4))
            ineq.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, ineq)
        for r in range(n):
            out.append(" ".join(str(grid[r * n + c]) for c in range(n)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    files = []
    if os.path.isdir(in_dir):
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if files:
        os.makedirs(out_dir, exist_ok=True)
        for f in files:
            with open(os.path.join(in_dir, f)) as fh:
                result = run(fh.read())
            with open(os.path.join(out_dir, f[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(run(sys.stdin.read()))


if __name__ == "__main__":
    main()
