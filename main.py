#!/usr/bin/env python3
"""0/1 Knapsack Blitz -- exact solver (Python 3.13, standard library only).

Reads one batch from /input/<id>.in (the only *.in file in /input) and
writes one answer per case to /output/<id>.out. Standard input/output are
not used.

Per case the cheapest exact method is picked from the bounds the case
meets (n = usable items, i.e. weight <= W and value > 0):
  * all usable items fit (total weight <= W) -> their total value
  * n * W <= 2,000,000                       -> DP over capacities
  * n * total value <= 2,000,000             -> DP over values
  * n <= 30                                   -> meet in the middle
  * anything else (cannot happen per the rules) -> Pareto-frontier DP
"""

import os
from bisect import bisect_right

LIMIT = 2_000_000
INPUT_DIR = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")


def dp_capacity(ws, vs, W):
    """Max value with capacity W. Cost O(n * W) list-comprehension steps."""
    dp = [0] * (W + 1)
    for w, v in zip(ws, vs):
        if w > W:
            continue
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def dp_value(ws, vs, V, W):
    """Min weight to reach each value; answer is the largest value whose
    min weight fits in W. Cost O(n * V) list-comprehension steps."""
    INF = 1 << 62
    dp = [INF] * (V + 1)
    dp[0] = 0
    for w, v in zip(ws, vs):
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp[:V + 1 - v])]
    for val in range(V, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _subsets(ws, vs, W):
    """All Pareto-optimal (weight, value) pairs of a half, sorted by weight
    with strictly increasing value."""
    states = [(0, 0)]
    for w, v in zip(ws, vs):
        states += [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        states.sort()
        out = []
        best = -1
        for sw, sv in states:
            if sv > best:
                best = sv
                out.append((sw, sv))
        states = out
    return states


def mitm(ws, vs, W):
    """Meet in the middle for n <= 30."""
    n = len(ws)
    h = n // 2
    left = _subsets(ws[:h], vs[:h], W)
    right = _subsets(ws[h:], vs[h:], W)
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    best = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > best:
                best = t
    return best


def frontier(ws, vs, W):
    """Pareto-frontier DP (safety net; the rules guarantee a case always
    meets one of the four bounds above, so this should never run)."""
    states = _subsets(ws, vs, W)
    return states[-1][1] if states else 0


def solve_case(ws, vs, tot_w, tot_v, W):
    n = len(ws)
    if n == 0 or tot_w <= W:
        return tot_v
    cw = n * W
    cv = n * tot_v
    if cw <= LIMIT and cw <= cv:
        return dp_capacity(ws, vs, W)
    if cv <= LIMIT:
        return dp_value(ws, vs, tot_v, W)
    if n <= 30:
        return mitm(ws, vs, W)
    return frontier(ws, vs, W)


def main():
    names = [f for f in os.listdir(INPUT_DIR) if f.endswith(".in")]
    in_name = names[0]
    case_id = in_name[:-3]
    with open(os.path.join(INPUT_DIR, in_name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    out = []
    if nums:
        p = 0
        T = nums[p]
        p += 1
        for _ in range(T):
            N = nums[p]
            W = nums[p + 1]
            p += 2
            ws = []
            vs = []
            tot_w = 0
            tot_v = 0
            for _ in range(N):
                w = nums[p]
                v = nums[p + 1]
                p += 2
                if w <= W and v > 0:
                    ws.append(w)
                    vs.append(v)
                    tot_w += w
                    tot_v += v
            out.append(str(solve_case(ws, vs, tot_w, tot_v, W)))
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, case_id + ".out"), "w") as f:
        if out:
            f.write("\n".join(out))
            f.write("\n")


if __name__ == "__main__":
    main()
