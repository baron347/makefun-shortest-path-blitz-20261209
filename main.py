"""Shortest Path Blitz — fast exact single-source shortest path solver.

Reads one case from /input/<id>.in and writes one answer per query line to
/output/<id>.out. Python 3.13, standard library only, no network.

Method: Dijkstra with a binary heap, once per distinct query source, stopping
as soon as every target of that source is settled. Distances are exact Python
integers (answers can pass 2**53), zero-weight edges and parallel edges are
handled, s == t answers 0, unreachable answers -1.
"""

import os
import sys
from heapq import heappop, heappush


def find_case():
    """Return (input_path, output_path_or_None).

    With no arguments the grader contract applies: /input holds exactly one
    <id>.in file and the answers go to /output/<id>.out. For local runs an
    input file (or directory holding one .in file) and an output file (or
    directory) may be given as arguments.
    """
    args = sys.argv[1:]
    if args:
        first = args[0]
        if os.path.isfile(first):
            return first, (args[1] if len(args) > 1 else None)
        if os.path.isdir(first):
            names = sorted(f for f in os.listdir(first) if f.endswith(".in"))
            if names:
                return os.path.join(first, names[0]), (
                    args[1] if len(args) > 1 else None
                )
        cand = os.path.join("/input", first if first.endswith(".in")
                            else first + ".in")
        if os.path.isfile(cand):
            return cand, (args[1] if len(args) > 1 else None)
    names = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    if not names:
        raise SystemExit("no .in file in /input")
    return os.path.join("/input", names[0]), None


def solve(nums):
    n = nums[0]
    m = nums[1]
    q = nums[2]
    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        adj[u].append((v, w))
    ans = [None] * q
    by_src = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s == t:
            ans[qi] = 0
        else:
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(qi, t)]
            else:
                lst.append((qi, t))
    # Reused distance/seen arrays with a per-source stamp: no O(N) clearing
    # per source, which matters on the many-sources test.
    dist = [0] * n
    seen = [0] * n
    mark = 0
    push = heappush
    pop = heappop
    for s, qlist in by_src.items():
        mark += 1
        targets = {}
        for qi, t in qlist:
            lst = targets.get(t)
            if lst is None:
                targets[t] = [qi]
            else:
                lst.append(qi)
        left = len(targets)
        dist[s] = 0
        seen[s] = mark
        heap = [(0, s)]
        while heap and left:
            d, u = pop(heap)
            if seen[u] != mark or dist[u] != d:
                continue
            hit = targets.get(u)
            if hit is not None:
                for qi in hit:
                    ans[qi] = d
                left -= 1
                if not left:
                    break
            for v, w in adj[u]:
                nd = d + w
                if seen[v] != mark or nd < dist[v]:
                    seen[v] = mark
                    dist[v] = nd
                    push(heap, (nd, v))
        for qi, _t in qlist:
            if ans[qi] is None:
                ans[qi] = -1
    return ans


def main():
    in_path, out_arg = find_case()
    with open(in_path, "rb") as f:
        data = f.read()
    ans = solve(list(map(int, data.split())))
    if out_arg is None:
        stem = os.path.basename(in_path)[:-3]
        out_path = os.path.join("/output", stem + ".out")
    elif os.path.isdir(out_arg) or out_arg.endswith("/"):
        stem = os.path.basename(in_path)[:-3]
        out_path = os.path.join(out_arg, stem + ".out")
    else:
        out_path = out_arg
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(("\n".join(map(str, ans)) + "\n").encode())


if __name__ == "__main__":
    main()
