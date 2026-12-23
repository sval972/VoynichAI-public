"""GRADE-BLIND CUSTODIAN ONLY. Call from the project root. No reader or scoring code.

count checks admission. build seals one private secret and writes the frozen calls;
verify rebuilds and byte-checks against that same secret. Neither operation grades.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import hmac
import json
import math
import os
from pathlib import Path
import re
import secrets
import unicodedata
import xml.etree.ElementTree as ET

from proiel_seed_feasibility import ADDRESS, CACHE, GOTHIC_TRAIN, chapter_split, derangement, rank


PRIVATE = Path("results/preparation/20261203_proiel_custody")
PUBLIC = Path("results/exploratory/20261203_proiel_roster.json")
KS = (2, 4, 8)
PINS = {
    CACHE / "greek-nt.xml": "93f868f54109acf305c0bd5f465e65509c90798ac176ddd20b09ebcfae9f422f",
    CACHE / "gothic-nt.xml": "13806b7fb2a46b01e1de4fd3062152c2a38989ecf42b0f7909f8a59e241eb0d2",
    CACHE / "greek-train.conllu": "3a36045781d53f32c7d089cd324c79d2706c597ed8ba7ae07059183b86404227",
    GOTHIC_TRAIN: "328b605afa4d7f962e5840eb820723ce661b24ded68dfee482d590defe850639",
}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def source(language, allowlist):
    """Only retrieve a spelling after admission. Ineligible sentences can veto partial verses."""
    allowed_ids = set(re.findall(rb"^# sent_id = (\d+)\s*$", allowlist.read_bytes(), re.M))
    blocked = set()
    rows = defaultdict(list)
    for _, sentence in ET.iterparse(CACHE / (language + "-nt.xml"), events=("end",)):
        if sentence.tag != "sentence":
            continue
        allowed = sentence.attrib["id"].encode() in allowed_ids
        for token in sentence.iter("token"):
            if "form" not in token.attrib or token.get("part-of-speech") == "u-":
                continue
            match = ADDRESS.fullmatch(token.get("citation-part", ""))
            if not match:
                continue
            addr = (match[1], int(match[2]), int(match[3]))
            if not allowed:
                blocked.add(addr)
            elif token.get("form"):
                rows[addr].append(unicodedata.normalize("NFC", token.attrib["form"]))
        sentence.clear()
    return {a: forms for a, forms in rows.items() if a not in blocked}


def feature(words, freq):
    return len(words), round(sum(math.log2(max(1, freq[w])) for w in words) / len(words))


def close_enough(x, y):
    return abs(x[0] - y[0]) <= 2 and abs(x[1] - y[1]) <= 1


def roster():
    for path, expected in PINS.items():
        check(digest(path.read_bytes()) == expected, "source pin mismatch")
    greek = source("greek", CACHE / "greek-train.conllu")
    gothic = source("gothic", GOTHIC_TRAIN)
    common = sorted(greek.keys() & gothic.keys())
    splits = chapter_split(common)
    chapters = defaultdict(list)
    dev_frequency = Counter()
    for a in common:
        chapters[a[:2]].append(a)
        if splits[a[:2]] == "dev":
            dev_frequency.update(gothic[a])
    check((len(greek), len(gothic), len(common), len(chapters)) == (6772, 2253, 2064, 90),
          "extent differs from feasibility")
    seed_chapter = {}
    for c in sorted(chapters, key=lambda c: rank("seed-chapter", c)):
        if splits[c] == "dev" and len(chapters[c]) >= 8:
            seed_chapter.setdefault(c[0], c)
    plans = {"dev": [], "reserve": []}
    exclusion = []
    for c, addresses in sorted(chapters.items()):
        part = splits[c]
        if c == seed_chapter.get(c[0]):
            exclusion.append((c, part, "seed_chapter"))
            continue
        if c[0] not in seed_chapter:
            exclusion.append((c, part, "no_same_book_seed_chapter"))
            continue
        freq = dev_frequency
        if part == "dev":
            freq = freq.copy()
            for a in addresses:
                freq.subtract(gothic[a])
        geom = {a: feature(gothic[a], freq) for a in addresses}
        for q in sorted(addresses, key=lambda a: rank("reserve-geometry", a)):
            alternatives = [a for a in addresses if a != q and close_enough(geom[q], geom[a])]
            if len(alternatives) < 4:
                continue
            wrong = sorted(alternatives, key=lambda a: rank("wrong-passage", a))[:4]
            seeds = sorted(chapters[seed_chapter[c[0]]], key=lambda a: rank("verse", a))[:8]
            check(len(set(seeds)) == 8 and all(s[:2] != c and s[0] == c[0] for s in seeds),
                  "seed chapter overlaps query or wrong book")
            plans[part].append(dict(query=q, wrong=wrong, seeds=seeds,
                                    geometry=[geom[a] for a in [q, *wrong]],
                                    seed_features=[feature(gothic[s], freq) for s in seeds]))
            break
        else:
            exclusion.append((c, part, "no_four_same_chapter_decoys"))
    support = {part: dict(chapters=len(rows), books=len({r["query"][0] for r in rows}))
               for part, rows in plans.items()}
    support["excluded_chapters"] = dict(Counter(f"{part}_{why}" for c, part, why in exclusion))
    support["common_verses"] = len(common)
    support["distinct_common_chapters"] = len(chapters)
    for part, rows in plans.items():
        distinct = {tuple(a[:2]) for row in rows for a in [row["query"], *row["wrong"]]}
        check(len(distinct) == len(rows), "one pair per chapter required")
    return greek, gothic, plans, exclusion, support


def token(secret, *parts):
    return hmac.digest(secret, encode(parts), "sha256")[:16].hex()


def containers(secret, rows, greek, gothic):
    inputs, truth = {}, {}
    for row in rows:
        q, wrong, seeds = row["query"], row["wrong"], row["seeds"]
        query_id = token(secret, "chapter-query", q)
        for k in KS:
            displaced = derangement(tuple(row["seed_features"][:k]))
            for present in (False, True):
                serial = token(secret, "call", query_id, k, present)
                local = lambda kind, value: token(secret, "namespace", serial, kind, value)
                vocab = {"left": {}, "right": {}}

                def bag(side, words):
                    table = vocab[side]
                    for word in set(words) - table.keys():
                        table[word] = local(side, word)
                    return sorted(table[w] for w in words)

                seed_bags = [[bag("left", greek[s]), bag("right", gothic[s])] for s in seeds[:k]]
                offered = [q, *wrong[:3]] if present else wrong
                # Handle sorting produces an independent random order on every call.
                offers = {local("offer", a): bag("right", gothic[a]) for a in offered}
                value = dict(seeds=seed_bags, query=bag("left", greek[q]),
                             offers=offers, derangement=displaced)
                handles = [h for table in vocab.values() for h in table.values()]
                check(len(handles) == len(set(handles)) and len(offers) == 4 and serial not in inputs,
                      "handle collision")
                inputs[serial] = value
                truth[serial] = dict(book=q[0], chapter=q[1], query_id=query_id, k=k,
                                     present=present, answer=local("offer", q) if present else None)
    return inputs, truth


def save_first(path, raw, verify_only=False):
    if path.exists():
        check(path.read_bytes() == raw, "sealed byte mismatch: " + path.name)
    elif verify_only:
        raise ValueError("missing sealed file: " + path.name)
    else:
        with path.open("xb") as out:
            out.write(raw)
            out.flush()
            os.fsync(out.fileno())


def private_secret(verify_only):
    if not verify_only:
        PRIVATE.mkdir(parents=True, exist_ok=True)
    save_first(PRIVATE / ".gitignore", b"*\n!.gitignore\n", verify_only)
    path = PRIVATE / "secret.bin"
    if not path.exists():
        if verify_only or any(p.name != ".gitignore" for p in PRIVATE.iterdir()) or PUBLIC.exists():
            raise ValueError("missing existing secret; forbidden to re-randomize")
        save_first(path, secrets.token_bytes(32))
    secret = path.read_bytes()
    check(len(secret) == 32, "incomplete secret; forbidden to re-randomize")
    return secret


def run(mode):
    greek, gothic, plans, exclusion, support = roster()
    if mode == "count":
        return support
    check(support["reserve"]["chapters"] >= 30 and support["reserve"]["books"] >= 10,
          "insufficient historical admission")
    verify_only = mode == "verify"
    secret = private_secret(verify_only)
    files = {"secret.bin": digest(secret)}
    for part, rows in plans.items():
        for kind, container in zip(("inputs", "truth"), containers(secret, rows, greek, gothic)):
            name = f"{part}_{kind}.json"
            raw = encode(container)
            save_first(PRIVATE / name, raw, verify_only)
            files[name] = digest(raw)
    raw = encode(dict(plans=plans, excluded=exclusion))
    save_first(PRIVATE / "roster.json", raw, verify_only)
    files["roster.json"] = digest(raw)
    receipt = dict(support=support, sha256=files, counts_per_chapter=dict(primary=2, all_k=6),
                   selection="one chapter per query, four same-chapter decoys; address-hash order",
                   private_source="pinned PROIEL 20180408 via r2.15 TRAIN allowlists",
                   scope="passage addresses only; no word-alignment or lexical-equivalence grades")
    save_first(PUBLIC, (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode(), verify_only)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("count", "build", "verify"))
    print(json.dumps(run(parser.parse_args().mode), indent=2))
