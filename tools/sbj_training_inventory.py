"""Count stable TRAIN motifs; return coverage on masked VAL metadata only."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re
import subprocess

from tools.sbj_opportunity import SOURCE, max_size, separate


def fetch_training(name, expected):
    if not re.fullmatch(r"[A-Z0-9]+_f(?:103|105|106|111)[rv]\.\d\d_1\.dic", name):
        raise ValueError("Outside TRAIN residuals")
    url = "https://www.ic.unicamp.br/~stolfi/PUB/EXPORT/voynich/Notes/077/dics/" + name
    command = ("$ErrorActionPreference='Stop';$r=Invoke-WebRequest -UseBasicParsing -TimeoutSec 30 -Uri '"
               +url+"';$s=$r.RawContentStream;$s.Position=0;$s.CopyTo([Console]::OpenStandardOutput())")
    raw = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", command],
                         check=True, capture_output=True).stdout
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Changed TRAIN source")
    return [line.split("|")[4].strip() for line in raw.decode().splitlines() if line and not line.startswith("#")]


def near_center(window, sizes):
    if len(window) != 36:
        raise ValueError("Expected 18 printed units per half-window")
    # Each substring crosses or touches the midpoint within two transcription units.
    return {window[start:start+n] for n in sizes for start in range(18-n-1, 21)
            if re.fullmatch("[a-z]+", window[start:start+n])}


def tally_training(records, targets, sizes):
    gains = defaultdict(set)
    losses = set()
    for folio, source, other, hanzi in records:
        local = near_center(source, sizes)
        wrong = near_center(other, sizes)
        for motif in local-wrong:
            gains[hanzi, motif].add(folio)
        losses.update((hanzi, motif) for motif in wrong-local)
    supported = {ch for (ch,motif), leaves in gains.items()
                 if len(leaves)>=2 and (ch,motif) not in losses}
    strict = [v for v in targets if v[0] in supported]
    return {"training_characters":len(supported), "held_characters":len({v[0] for v in strict}),
            "held_occurrences":len(strict), "by_leaf":dict(sorted(Counter(v[1] for v in strict).items()))}


def main():
    source = json.loads((SOURCE/"opportunity_metadata.json").read_bytes())
    catalog = {r["file"]:r for r in json.loads((SOURCE/"eligible_dictionary_index.json").read_bytes())}
    entries = {(m["herb"], (m["side"], m["line"])):(m, r)
               for r in source if (m:=catalog[r["file"]])["stage"]==1}
    excluded = {v for r in source if catalog[r["file"]]["stage"]==0 for row in r["rows"] for v in row["ch"]}
    edges = set(entries)
    cap = max_size(edges)
    forced = {e for e in edges if max_size(edges-{e})<cap}
    all_training = []
    all_targets = []
    for e in sorted(forced):
        m, r = entries[e]
        if m["herb"]=="ROOS":
            continue
        rows = [dict(v) for v in r["rows"]]
        if m["split"]=="train":
            windows = fetch_training(m["file"],r["sha256"])
            for v, window in zip(rows, windows, strict=True):
                v["window"]=window
        for gap in separate(rows):
            for i,v in enumerate(gap):
                j=len(gap)-1-i
                ch,=v["ch"]
                if abs(i-j)<3 or ch in excluded or ch==gap[j]["ch"][0]:
                    continue
                if m["split"]=="train":
                    all_training.append((m["folio"],v["window"],gap[j]["window"],ch))
                elif m["split"]=="validation":
                    all_targets.append((ch,m["folio"]))
                else:
                    raise ValueError("Unrecognized split")
    print(json.dumps({key:tally_training(all_training,all_targets,sizes) for key,sizes in
                      (("lengths_3_to_5",(3,4,5)),("lengths_2_to_5",(2,3,4,5)))},indent=2))


if __name__=="__main__":
    main()
