#!/usr/bin/env python3
"""Shortest Path Blitz -- fastest single-source shortest path solver.

Reads ONE case and writes one exact integer answer per query.
Input format (whitespace-separated integers):
    N M Q
    M lines: u v w   (directed edge u -> v with non-negative weight w)
    Q lines: s t     (query: shortest distance from s to t)
Output: Q lines, one per query in input order:
    exact shortest distance, 0 when s == t, -1 when unreachable.
Algorithm: Dijkstra with a binary heap, run once per distinct query
source, stopping as soon as every target of that source is settled.
Distance/seen arrays are reused across sources with a stamp, so no
O(N) clear is needed per source. Exact Python ints only -- no floats.
Stdlib only.

Invocation:
    main.py <infile> <outfile>   one case, explicit files
    main.py <indir> <outdir>     first *.in (sorted) in indir
    main.py <input>              output goes to /output/<id>.out
    main.py                      reads /input, writes /output
When the output argument is an existing directory, the answer file is
<input-stem>.out inside it; otherwise the argument is the file itself.
"""
import os
import sys
from heapq import heappop, heappush

DEFAULT_INPUT_DIR = "/input"
DEFAULT_OUTPUT_DIR = "/output"


def parse(data):
    nums = list(map(int, data.split()))
    if len(nums) < 3:
        raise ValueError("input too short: need N M Q header")
    n, m, q = nums[0], nums[1], nums[2]
    if n < 0 or m < 0 or q < 0:
        raise ValueError("negative N, M or Q")
    if len(nums) < 3 + 3 * m + 2 * q:
        raise ValueError("input truncated: fewer numbers than N, M, Q declare")
    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u, v, w = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        adj[u].append((v, w))
    queries = []
    for _ in range(q):
        queries.append((nums[i], nums[i + 1]))
        i += 2
    return n, adj, queries


def solve(n, adj, queries):
    by_src = {}
    for qi, (s, t) in enumerate(queries):
        by_src.setdefault(s, []).append((qi, t))
    ans = [-1] * len(queries)
    dist = [0] * n
    seen = [0] * n
    mark = 0
    for s, qlist in by_src.items():
        pending = {}
        for qi, t in qlist:
            if s == t:
                ans[qi] = 0
            else:
                pending.setdefault(t, []).append(qi)
        if not pending:
            continue
        if not adj[s]:
            continue
        mark += 1
        dist[s] = 0
        seen[s] = mark
        heap = [(0, s)]
        left = len(pending)
        while heap and left:
            d, u = heappop(heap)
            if seen[u] != mark or dist[u] != d:
                continue
            if u in pending:
                for qi in pending.pop(u):
                    ans[qi] = d
                left -= 1
                if not left:
                    break
            for v, w in adj[u]:
                nd = d + w
                if seen[v] != mark or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = mark
                    heappush(heap, (nd, v))
    return ans


def first_case(indir):
    names = sorted(f for f in os.listdir(indir) if f.endswith(".in"))
    if not names:
        raise FileNotFoundError("no .in case in %s" % indir)
    return names[0]


def resolve_out(out_arg, stem):
    if os.path.isdir(out_arg):
        return os.path.join(out_arg, stem + ".out")
    return out_arg


def main(argv):
    if len(argv) >= 3:
        src, out_arg = argv[1], argv[2]
    elif len(argv) == 2:
        src, out_arg = argv[1], DEFAULT_OUTPUT_DIR
    else:
        src, out_arg = DEFAULT_INPUT_DIR, DEFAULT_OUTPUT_DIR
    if os.path.isdir(src):
        name = first_case(src)
        in_path = os.path.join(src, name)
        stem = name[:-3]
    else:
        in_path = src
        stem = os.path.splitext(os.path.basename(src))[0]
    out_path = resolve_out(out_arg, stem)
    with open(in_path, "rb") as f:
        data = f.read()
    n, adj, queries = parse(data)
    ans = solve(n, adj, queries)
    with open(out_path, "w") as f:
        f.write("\n".join(str(a) for a in ans))
        if ans:
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
