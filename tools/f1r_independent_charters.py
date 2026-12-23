"""Replay the predeclared calibration on the LLCT documentary FORM layer."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import re

from tools.partial_column_incidence import KEYS, OUT, encode, latin

SOURCE = Path("literature/raw/LLCT_INCIDENCE")


def read_charters():
    documents = defaultdict(list)
    seen = set()
    receipt = json.loads((SOURCE / "receipt.json").read_bytes())
    expected = {r["file"]:r["sha256"] for r in receipt["files"] if r["file"].endswith(".conllu")}
    for path in sorted(SOURCE.glob("*.conllu")):
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != expected.pop(path.name):
            raise ValueError(f"Changed LLCT source {path.name}")
        for sentence in raw.decode("utf8").strip().split("\n\n"):
            ref = re.search(r"document_id='([\d:]+)'-span='(\d+)'", sentence)
            serial = re.search(r"^# sent_id = (.+)$", sentence, re.M)[1]
            assert ref and serial not in seen
            seen.add(serial)
            doc = documents[ref[1]]
            last = 0
            for line in sentence.splitlines():
                if line.startswith("#"):
                    continue
                index, form, _, pos, *_ = line.split("\t")
                if "." in index:
                    continue
                if "-" in index:
                    last = int(index.split("-")[1])
                elif int(index) <= last or pos == "PUNCT":
                    continue
                doc.append(latin(form))
    assert not expected and len(documents) == 521
    return documents


def evaluate_forms(forms, floors):
    unresolved = sum(not re.fullmatch("[a-z]+", word) for word in forms)
    counts = Counter(word for word in forms if re.fullmatch("[a-z]+", word))
    outcomes = {}
    for side, key in KEYS.items():
        converted = [(encode(w, key), n) for w, n in counts.items()]
        possible = {l: unresolved + sum(n for surface, n in converted if sign in surface)
                    for l, sign in key.items()}
        failed = [l for l in key if 100 * possible[l] < round(100 * floors[l]) * len(forms)]
        outcomes[side] = dict(canonical=failed, conservative=[l for l in failed if (side,l)!=("right","i")],
                              possible=possible)
    return dict(words=len(forms), unresolved=unresolved, columns=outcomes)


def run():
    documents = read_charters()
    hist = json.loads((OUT / "incidence.json").read_bytes())
    floors = {l:min(hist["floors"][kind]["either"][l] for kind in ("abbr","expan"))
              for l in hist["floors"]["abbr"]["either"]}
    panels = []
    pending = []
    for name in sorted(documents, key=lambda s: tuple(map(int,s.split(":")))):
        pending.append(name)
        if sum(len(documents[k]) for k in pending) >= 7500:
            panels.append(pending)
            pending = []
    if pending:
        panels.append(pending)
    output = dict(files={p.name:sha256(p.read_bytes()).hexdigest() for p in SOURCE.glob("*.conllu")},
        documents={name:evaluate_forms(ws,floors) for name,ws in documents.items()},
        panels=[dict(ids=ids, **evaluate_forms([w for name in ids for w in documents[name]],floors))
                for ids in panels])
    (OUT/"llct.json").write_text(json.dumps(output,separators=(",",":"))+"\n")
    for records in (output["documents"].values(),output["panels"]):
        print(len(records),sum(r["words"] for r in records),
              {side:sum(bool(r["columns"][side]["conservative"]) for r in records) for side in KEYS})


if __name__ == "__main__":
    run()
