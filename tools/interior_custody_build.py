"""Custodian only. Select by occurrence address; never use the missing letter in its selection."""
import hashlib
import hmac
import json
import re
import random
import secrets
from collections import Counter, defaultdict
from pathlib import Path

from interior_custody_fetch import PRIVATE, ROOT, SOURCES

PUBLIC = ROOT / "results/feasibility/interior_sign"
BLIND = PUBLIC / "blind"
LETTERS = set("'>&<}AbptvjHxd*rzs$SDTZEgfqklmnhwYy{")
MARKS = set('FNKaui~o`^#:@"[;, .!-+%]_')
FOLD = str.maketrans({">": "A", "<": "A", "{": "A", "&": "w", "}": "y"})


def keyparts(*parts):
    return json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    with path.open("xb") as out:
        out.write((json.dumps(data, ensure_ascii=True, separators=(",", ":")) + "\n").encode())


def field(name):
    return (SOURCES / (name + ".tf")).read_text(encoding="utf8").split("\n\n", 1)[1].splitlines()


def fields_nodes(name):
    prev = 0
    for line in field(name):
        parts = line.split("\t")
        if len(parts) == 2:
            prev = int(parts[0]) - 1
        prev += 1
        yield prev, parts[-1]


def syr():
    words, roots = field("word"), field("root")
    assert len(words) == len(roots) == 109640
    slots = dict(fields_nodes("oslots"))
    result, omitted = [], Counter()
    counter = 0
    chapter_range, = [line.split("\t")[0] for line in field("otype") if line.endswith("\tchapter")]
    first_chapter, last_chapter = map(int, chapter_range.split("-"))
    for chapter in range(first_chapter, last_chapter + 1):
        lo, hi = map(int, slots[chapter].split("-"))
        assert lo == counter + 1
        counter = hi
        for i in range(lo, hi + 1):
            word, root = words[i - 1], roots[i - 1]
            if not word or any(not (0x710 <= ord(c) <= 0x72f) for c in word):
                omitted["nonletter_or_compound_slot"] += 1
                continue
            rr = (root,) if root and all(0x710 <= ord(c) <= 0x72f for c in root) else ("?",)
            result.append((str(chapter), str(i), word, rr, word))
    assert counter == len(words)
    return result, omitted


def qac():
    text = (SOURCES / "qac.txt").read_text(encoding="utf-8-sig")
    assert "Copyright (C) 2011 Kais Dukes" in text and "morphology, version 0.4" in text
    groups = defaultdict(list)
    for line in text.splitlines():
        if not line.startswith("("):
            continue
        loc, surface, _, feats = line.split("\t")
        sura, verse, word, seg = map(int, loc.strip("()").split(":"))
        groups[sura, verse, word].append((seg, surface, feats))
    result, omitted = [], Counter()
    for (sura, verse, rank), segments in groups.items():
        assert [seg for seg, _, _ in segments] == list(range(1, len(segments) + 1))
        raw = "".join(s for _, s, _ in segments)
        assert not (set(raw) - LETTERS - MARKS)
        if " " in raw:
            omitted["internal_space_multiple_graphic_words"] += 1
            continue
        word = "".join(c for c in raw if c in LETTERS).translate(FOLD)
        if not word:
            omitted["no_base_letter"] += 1
            continue
        roots = set()
        for _, _, feats in segments:
            if "STEM" in feats.split("|"):
                labels = re.findall(r"(?:^|\|)ROOT:([^|]+)", feats)
                roots.update(labels or ["?"])
        result.append((str(sura), f"{sura}:{verse}:{rank}", word, tuple(sorted(roots or {"?"})), raw))
    assert len(groups) == 77429
    return result, omitted


def position_inventory(words):
    return Counter((len(w), i, a, b) for w in words
                   for i, (a, b) in enumerate(zip("^" + w, w + "$")))


def scramble(candidates, rng):
    groups = {k: [w for _, w in pairs] for k, pairs in candidates.items()}
    used = set(groups[True]) | set(groups[False])
    report = {}
    for partition, words in groups.items():
        original = words.copy()
        bylength = defaultdict(list)
        for i, w in enumerate(words):
            bylength[len(w)].append(i)
        swaps = 0
        for _ in range(10 * len(words)):
            i = rng.randrange(len(words))
            a = words[i]
            j = rng.choice(bylength[len(a)])
            if i == j or len(a) < 3:
                continue
            b = words[j]
            cut = rng.randrange(1, len(a)-1)
            if a[cut] != b[cut]:
                continue
            c, d = a[:cut+1]+b[cut+1:], b[:cut+1]+a[cut+1:]
            if c == d or c in used or d in used:
                continue
            used.difference_update([a,b])
            used.update([c,d])
            words[i], words[j] = c, d
            swaps += 1
        assert position_inventory(original) == position_inventory(words)
        report["held" if partition else "fit"] = {"attempts": 10*len(words), "swaps": swaps,
            "changed_words": sum(x != y for x,y in zip(original,words)),
            "adjacent_positions_including_endpoints_verified": True}
    assert len(used) == sum(map(len,groups.values()))
    return groups, report


def build(corpus, loader, seed, control=False):
    def mac(*parts):
        return hmac.new(seed, keyparts(corpus, control, *parts), hashlib.sha256).digest()

    def address(*parts):
        return hashlib.sha256(keyparts("interior-sign-20261202", corpus, *parts)).digest()

    rows, exclusions = loader()
    chapters = sorted({r[0] for r in rows}, key=lambda c: address("chapter", c))
    hold = set(chapters[:(len(chapters) + 2) // 5])
    catalog = {False: defaultdict(list), True: defaultdict(list)}
    for chapter, loc, word, roots, original in rows:
        catalog[chapter in hold][word].append((loc, chapter, roots, original))
    candidates = {}
    for test in [False, True]:
        selected = []
        for word, occ in catalog[test].items():
            if len(word) < (3 if test else 2):
                exclusions[("held" if test else "fit") + "_short_types"] += 1
                continue
            if test and word in catalog[False]:
                exclusions["held_seen_types"] += 1
                continue
            first = min(occ, key=lambda o: address("representative", o[0]))
            selected.append((first, word))
        selected.sort(key=lambda item: address("selection", item[0][0]))
        cap = 1800 if test else 6500
        exclusions[("held" if test else "fit") + "_over_cap_types"] = max(0, len(selected)-cap)
        candidates[test] = selected[:cap]

    if control:
        rendered, changes = scramble(candidates, random.Random(mac("swaps")))
    else:
        rendered = {k: [w for _, w in pairs] for k, pairs in candidates.items()}
        changes = {}
    alphabet = sorted({c for _, _, word, _, _ in rows for c in word}, key=lambda c: mac("sign", c))
    table = {c: i for i, c in enumerate(alphabet)}
    blind = {"train": [], "test": []}
    hidden = {"corpus": corpus, "control": control, "changes": changes,
              "chapters_total": len(chapters), "chapters_held": sorted(hold),
              "exclusions": dict(exclusions), "repository_slots_used": len(rows),
              "train": {}, "test": {}}
    for test, name in [(False, "train"), (True, "test")]:
        for ((loc, chapter, _, _), word), visible in zip(candidates[test], rendered[test], strict=True):
            labels = catalog[test][word]
            roots = sorted({root for _, _, rr, _ in labels for root in rr})
            uid = mac("word", loc).hex()[:24]
            symbols = [table[c] for c in visible]
            private = {"root": roots, "chapter": chapter, "loc": loc,
                       "distinct_source_spellings": len({o[3] for o in labels})}
            if test:
                i = 1 + int.from_bytes(address("interior", loc), "big") % (len(word)-2)
                private["expected"] = symbols[i]
                symbols[i] = None
            blind[name].append({"id": uid, "word": symbols})
            hidden[name][uid] = private
        blind[name].sort(key=lambda row: mac("presentation", row["id"]))
    assert len(set(hidden["train"]) | set(hidden["test"])) == sum(map(len, blind.values()))
    opaque = mac("panel").hex()[:20]
    bpath, hpath = BLIND / (opaque + ".json"), PRIVATE / (opaque + ".key.json")
    save(hpath, hidden)
    save(bpath, blind)
    return {"panel": opaque, "payload_sha256": digest(bpath), "key_sha256": digest(hpath),
            "train_types": len(blind["train"]), "test_types": len(blind["test"])}


def main():
    seedpath = PRIVATE / "secret.bin"
    if not seedpath.exists():
        with seedpath.open("xb") as f:
            f.write(secrets.token_bytes(32))
    seed = seedpath.read_bytes()
    assert len(seed) == 32
    BLIND.mkdir(parents=True, exist_ok=True)
    # Validate both sources before serializing either protected panel.
    for loader in (qac, syr):
        loader()
    receipts = [build(name, loader, seed, control) for name, loader in [("qac", qac), ("syrnt", syr)]
                for control in (False, True)]
    save(PUBLIC / "custody_commitment.json", {"sources_sha256": digest(PRIVATE / "source_receipt.json"),
         "builder_sha256": digest(Path(__file__)), "seed_sha256": digest(seedpath),
         "panels": sorted(receipts, key=lambda row: row["panel"])})


if __name__ == "__main__":
    main()
