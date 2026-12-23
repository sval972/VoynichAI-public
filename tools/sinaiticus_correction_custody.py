"""Join only the named, already-frozen Sinaiticus first-hand ledger to its correction layer.

A contiguous loss with a unique original address can locate an editorial deletion.
Neither the deleted spelling nor the matching donor set identifies the scribe's motive.
"""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import unicodedata
import xml.etree.ElementTree as ET

SRC = Path("downloads/sinaiticus_20261203")
OUT = Path("results/preparation/20261203_sinaiticus")
BOOKS = {"Revelation": "59"}


def clean(text):
    return (
        "".join(c for c in unicodedata.normalize("NFD", text.lower()) if c.isalpha())
        .replace("ς", "σ")
        .replace("ϲ", "σ")
    )


def letters(el):
    if el.tag in {"ptr", "margin", "note", "gap", "supplied", "unclear"}:
        return ""
    return (el.text or "") + "".join(letters(ch) + (ch.tail or "") for ch in el)


def grade(name):
    frozen = json.loads((OUT / (name + "_counts.json")).read_bytes())
    file = SRC / (name + "_firsthand.json.gz")
    assert hashlib.sha256(file.read_bytes()).hexdigest() == frozen["ledger_sha256"]
    assert (
        hashlib.sha256((SRC / "v105.xml").read_bytes()).hexdigest()
        == frozen["source_sha256"]
    )
    obj = json.loads(gzip.decompress(file.read_bytes()))
    words = obj["words"]
    pairs = obj["pairs"]
    index = defaultdict(list)
    for row in words:
        index[row["verse"], row["n"]].append(row["index"])
    book = ET.parse(SRC / "v105.xml").find(
        ".//div[@type='book'][@n='" + BOOKS[name] + "']"
    )
    loci = {}
    outcomes = Counter()
    for chap in book.findall("div[@type='chapter']"):
        for verse in chap.findall("ab"):
            v = chap.get("n") + ":" + verse.get("n")

            # Apps in marginalia have no independent word occurrence in the ledger.
            def apps(el):
                if el.tag in {"margin", "note", "ptr"}:
                    return
                if el.tag == "app":
                    yield el
                    return
                for ch in el:
                    yield from apps(ch)

            for serial, app in enumerate(apps(verse)):
                mains = app.findall("rdg[@type='main-corr']")
                assert len(mains) == 1
                main = mains[0]
                if any(
                    el.tag in {"gap", "unclear", "supplied", "app"}
                    for el in main.iter()
                ):
                    outcomes["uncertain_original_apparatus"] += 1
                    continue
                forms = []
                ids = []
                unsafe = False
                for w in main.iter("w"):
                    x = clean(letters(w))
                    if not x:
                        continue
                    match = index[v, w.get("n")]
                    if len(match) != 1 or clean(words[match[0]]["raw"]) != x:
                        unsafe = True
                        break
                    forms.append(x)
                    ids.append(match[0])
                if unsafe:
                    outcomes["unreconciled_original_apparatus"] += 1
                    continue
                for alt in app.findall("rdg[@type='corr']"):
                    hand = alt.get("n")
                    idv = (v, serial)
                    if any(
                        el.tag in {"gap", "unclear", "supplied", "app", "ptr"}
                        for el in alt.iter()
                    ):
                        outcomes["unresolved_correction_reading"] += 1
                        continue
                    new = [f for w in alt.iter("w") if (f := clean(letters(w)))]
                    if new == forms:
                        outcomes["same_normalized_words"] += 1
                        continue
                    size = len(forms) - len(new)
                    cuts = (
                        [
                            i
                            for i in range(len(forms) - size + 1)
                            if forms[:i] + forms[i + size :] == new
                        ]
                        if size > 0
                        else []
                    )
                    if len(cuts) != 1:
                        outcomes[
                            "ambiguous_deletion_position"
                            if cuts
                            else "other_edit_or_addition"
                        ] += 1
                        continue
                    i = cuts[0]
                    removed = tuple(ids[i : i + size])
                    loci.setdefault(
                        removed, {"address": v, "hands": set(), "app": set()}
                    )
                    loci[removed]["hands"].add(hand)
                    loci[removed]["app"].add(idv)
                    outcomes["unique_contiguous_word_loss"] += 1
    freq = Counter(w["form"] for w in words if w["form"])

    def stratum(p, target_side):
        other = "right" if target_side == "left" else "left"
        pos = p[other]
        k = p["k"]
        w = words[pos : pos + k]
        n = p["gap"]
        first = words[p["left"]]
        last = words[p["right"] + k - 1]
        return (
            k,
            0 if n == 0 else 1 if n <= 2 else 2,
            len({x["form"] for x in w}),
            first["start"][2] == last["end"][2],
            tuple(
                1
                if freq[x["form"]] == 1
                else 2
                if freq[x["form"]] <= 4
                else 3
                if freq[x["form"]] <= 15
                else 4
                for x in w
            ),
        )

    # Count alternative donor positions available at the SAME physical recipient, with
    # all the prospective nuisance descriptors equal. This is conservative: all
    # alternative sites are ambiguity, never an automatic "wrong donor" key.
    def physical(removed):
        out = []
        for p in pairs:
            for side in ("left", "right"):
                i = p[side]
                if set(range(i, i + p["k"])) <= set(removed):
                    other = "right" if side == "left" else "left"
                    s = stratum(p, side)
                    matches = {
                        z[other2]
                        for z in pairs
                        for a, other2 in (("left", "right"), ("right", "left"))
                        if z[a] == i
                        and z["k"] == p["k"]
                        and z[other2] != p[other]
                        and stratum(z, a) == s
                    }
                    out.append(
                        {
                            "target": i,
                            "direction": "later" if side == "right" else "earlier",
                            "donor": p[other],
                            "n": p["k"],
                            "gap": p["gap"],
                            "class": p["classes"],
                            "same_target_alternate_donor_indices": sorted(matches),
                        }
                    )
        return out

    out = []
    for ids, x in sorted(loci.items()):
        pos = [words[i]["start"] for i in ids]
        out.append(
            {
                "address": x["address"],
                "target_indices": ids,
                "word_numbers": [words[i]["n"] for i in ids],
                "physical_starts": pos,
                "hands": sorted(x["hands"]),
                "matches": physical(ids),
            }
        )
    facts = {
        "book": name,
        "frozen_ledger": frozen["ledger_sha256"],
        "source_sha256": frozen["source_sha256"],
        "correction_comparison": dict(outcomes),
        "omission_loci": out,
    }
    if name == "Revelation":
        # The source paper also describes a partial stroke cancellation / replacement.
        for v, n in (
            ("13:3", "16"),
            ("17:12", "18"),
            ("13:10", "21"),
            ("18:3", "27"),
            ("21:8", "3"),
            ("22:10", "8"),
        ):
            ix = index[v, n]
            assert len(ix) == 1
            facts.setdefault("exposed_examples", []).append(
                {
                    "address": v,
                    "word": n,
                    "index": ix[0],
                    "location": words[ix[0]]["start"],
                    "pairs": physical(ix),
                }
            )
        facts["retained_case"] = {
            "address": "18:10",
            "words": [
                {"number": words[i]["n"], "location": words[i]["start"]}
                for n in ("11", "12")
                for i in index["18:10", n]
            ],
            "word_pair_in_frozen_census": any(
                p["left"] == index["18:10", "11"][0]
                and p["right"] == index["18:10", "12"][0]
                and p["k"] == 1
                for p in pairs
            ),
        }
    return facts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("book", choices=BOOKS)
    name = parser.parse_args().book
    results = grade(name)
    target = OUT / (name + "_correction_custody.json")
    payload = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode()
    if target.exists() and target.read_bytes() != payload:
        raise ValueError("Custody replay differs")
    target.write_bytes(payload)
    print(name, results["correction_comparison"], len(results["omission_loci"]))
    print(
        [
            (x["address"], x["word_numbers"], x["hands"], len(x["matches"]))
            for x in results["omission_loci"]
            if x["matches"]
        ]
    )
