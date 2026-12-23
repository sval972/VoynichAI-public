"""Counts only on the released numeric history-key ledger. Never opens a source text."""
from hashlib import sha256
import json
from pathlib import Path

p=Path("results/preparation/phase1/history_key_capacity.json")
data=json.loads(p.read_bytes())
excluded={"Livy","Voltaire","Guizot","Sallust","Villani","Caesar","Tacitus","Michelet","Thiers","Machiavelli"}
assert set(data)-excluded=={"Compagni","Guicciardini"}
out={}
for author in sorted(set(data)-excluded):
    d=data[author]
    # Count direct witnesses already recorded. Do not choose any particular four.
    continuous=[]
    for triple in d["triples"]:
        (p1,a,b),(p2,c,e),(p3,f,g)=triple
        assert (b-a,e-c,g-f)==(480,144,144)
        if p1==p2==p3 and b==c and e==f:
            continuous.append((p1,a,g))
    continuous.sort()
    assert all(p!=q or b<=c for (p,a,b),(q,c,e) in zip(continuous,continuous[1:]))
    out[author]=dict(former_windows=d["prior_windows"],longest_clear=d["largest_clear_span"],
                     clear_letters=d["counts"]["clear_letters"],continuous_disjoint_witnesses=len(continuous))
print(json.dumps(dict(ledger_sha256=sha256(p.read_bytes()).hexdigest(),italian=out),sort_keys=True))

