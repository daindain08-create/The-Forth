"""Print all cut costs for an input walk on the pair in Figure 1."""
import argparse
import csv
import sys

G = {(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)}
H = G | {(3, 1), (1, 3)}

def prefixes(word, graph):
    """Minimum distance to a walk for each nonempty prefix, with free endpoints."""
    pred = [[u for u, v in graph if v == z] for z in range(4)]
    dp = [0] * 4
    costs = [0]
    for symbol in word:
        dp = [min(dp[u] for u in pred[v]) + (symbol != v) for v in range(4)]
        costs.append(min(dp))
    return costs

def cuts(s):
    if len(s) < 2 or any(c not in "0123" for c in s):
        raise ValueError("Use at least two symbols from 0, 1, 2, 3.")
    w = list(map(int, s))
    for i, edge in enumerate(zip(w, w[1:]), 1):
        if edge not in H:
            raise ValueError(f"Positions {i} and {i+1} do not form an input arc in H.")
    left = prefixes(w, G)
    right = prefixes(reversed(w), {(v, u) for u, v in G})
    for i in range(1, len(w)):
        a, b = left[i], right[len(w)-i]
        yield i, left[-1], a, b, left[-1] - a - b

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("word", nargs="?", default="302313023")
    args = parser.parse_args()
    try:
        rows = list(cuts(args.word))
    except ValueError as exc:
        parser.error(str(exc))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["cut", "whole", "left", "right", "saving"])
    writer.writerows(rows)
