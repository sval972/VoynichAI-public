"""Check the proposed screen against independent exact enumeration on invented ratings."""
from itertools import product
import json
from pathlib import Path
from random import Random

from src.statistics.campaign_ownership_screen import score

BASE = Path(__file__).resolve().parents[1] / "results/E2360/ownership_followup"


def independent(matrix):
    valid = []
    outcomes = {}
    leaf_totals = [0, 0]
    differences = []
    candidates = []
    for leaf in range(2):
        diagonal = [matrix[leaf][0][0], matrix[leaf][2][2]]
        swapped = [matrix[leaf][0][2], matrix[leaf][2][0]]
        if None not in diagonal + swapped:
            differences.append(sum(diagonal) - sum(swapped))
        for j in range(2):
            start = j*2
            cells = [row[start:start+2] for row in matrix[leaf][start:start+2]]
            flat = cells[0] + cells[1]
            if None in flat:
                continue
            valid.append(cells)
            true = flat[0]
            leaf_totals[leaf] += 4*true - sum(flat)
            if true == 2 and None not in swapped and all(v < true for v in flat[1:] + swapped):
                candidates.append(2*leaf+j)
    baseline = sum(c[0][0] for c in valid)
    # Independent target/control relabeling along the row and column axes.
    for bits in product((0, 1), repeat=2*len(valid)):
        s = sum(c[bits[2*i]][bits[2*i+1]] for i,c in enumerate(valid))
        outcomes[s] = outcomes.get(s, 0) + 1
    tail = sum(v for k,v in outcomes.items() if k >= baseline)
    n = sum(outcomes.values())
    passes = (len(valid) >= 3 and min(leaf_totals) > 0 and 20*tail <= n
              and bool(differences) and max(differences) > 0 and min(differences) >= 0 and bool(candidates))
    return n, tail, passes


def main():
    rng = Random(2360)
    blocks = {k:[(2*k+j,(8*k+2*j,8*k+2*j+1),(8*k+4+2*j,8*k+5+2*j)) for j in range(2)]
              for k in range(2)}
    checked = 0
    for trial in range(144):
        entries = [0, 1, 2] if trial % 2 else [0, 1, 2, None]
        matrix = [[[rng.choice(entries) for _ in range(4)] for _ in range(4)] for _ in range(2)]
        if trial % 6 == 0:
            # A positive signal with occasional missing or ambiguous comparisons.
            matrix = [[[2 if a == b and a%2 == 0 else rng.choice([0,0,1])
                        for b in range(4)] for a in range(4)] for _ in range(2)]
            if trial % 12:
                matrix[1][1][0] = None
        ratings = {(8*k+i,8*k+4+j):matrix[k][i][j] for k,i,j in product(range(2),range(4),range(4))}
        result = score(blocks, ratings)
        expected = independent(matrix)
        assert (result["permutations"],result["upper_tail_count"],result["advances"]) == expected
        checked += expected[0]
    record = dict(seed=2360, invented_matrices=144, enumerated_assignments=checked,
                  native_or_reader_inputs=0)
    (BASE/"synthetic_screen_audit.json").write_bytes((json.dumps(record,indent=2)+"\n").encode())
    print(record)


if __name__ == "__main__":
    main()
