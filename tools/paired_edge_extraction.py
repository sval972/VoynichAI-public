"""Standalone per-end extraction for E2375. Inputs are supplied by the scoped caller."""
import re

UNIT = re.compile(r"c[ktpf]h|ch|sh|[a-z]")


def endpoint(word, index):
    parts = UNIT.findall(word)
    return parts[index] if parts and "".join(parts)==word else None


def agreed_columns(records, first, last, require_complete=False):
    ends = {}
    for witness, row in records:
        n = int(row["locus_number"])
        if not first<=n<=last or witness not in ("IT","ZL") or (n,witness) in ends:
            raise ValueError("Out-of-range or duplicate reading")
        seg = row["segments"]
        ends[n,witness] = ((endpoint(seg[0],0),endpoint(seg[-1],-1))
                           if seg and not row["invalid_locus"] else (None,None))
    if require_complete and len(ends)!=2*(last-first+1):
        raise ValueError("Missing P3 witness record")
    columns = [[],[]]
    for n in range(first,last+1):
        for side in (0,1):
            a,b = [ends.get((n,w),(None,None))[side] for w in ("IT","ZL")]
            columns[side].append(a if a==b else None)
    return columns
