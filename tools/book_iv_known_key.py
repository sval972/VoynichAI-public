"""Exposed Book IV known-key bound. No manuscript reader, key fit or native input."""
from collections import Counter, defaultdict
from functools import cached_property
from pathlib import Path
import json
import re

from tools.book_iv_source_pilot import ALLOWED, ALPHABET, OUT, cases, digest, library, save


def inverse(salt):
    return dict(zip(ALPHABET, sorted(ALPHABET, key=lambda c: digest(salt+c)), strict=True))


ROWS = {v: "".join(k for k in ALPHABET if v in ALLOWED[k]) for v in ALPHABET}


def spans(words, start, k):
    end = -start
    found = set()
    for word in words:
        begin = end
        end += len(word)
        if begin >= 0 and end <= k:
            found.add((begin, end))
        if end >= k:
            break
    return found


def lock(catalog, inverse_key, prefix, k):
    decoded = "".join(inverse_key[c] for c in prefix)
    row = dict(prefix_length=len(prefix), candidates=None, work=None, address=None,
               location=None, letters=[None]*k, word_spans=[])
    if not prefix:
        return row
    regex = re.compile("(?=" + "".join("["+ROWS[c]+"]" for c in decoded) + ")")
    works, addresses, loc, n = set(), set(), None, 0
    letters = [set() for _ in range(k)]
    common_spans = None
    for passage in catalog:
        body = passage.body
        for m in regex.finditer(body):
            offset = m.start()
            n += 1
            loc = [passage.witness, passage.address, offset]
            works.add("PS" if passage.witness.startswith("BNF") else passage.witness)
            addresses.add(passage.address)
            start = offset + len(prefix)
            for i, options in enumerate(letters):
                options.add(body[start+i:start+i+1])
            if common_spans is None or common_spans:
                possibilities = spans(passage.words, start, k)
                common_spans = possibilities if common_spans is None else common_spans & possibilities
    row.update(candidates=n, work=next(iter(works)) if len(works)==1 else None,
               address=next(iter(addresses)) if len(addresses)==1 else None,
               location=loc if n==1 else None,
               letters=[next(iter(s)) if len(s)==1 and "" not in s else None for s in letters],
               word_spans=sorted(common_spans or []))
    return row


def main():
    truth = json.loads((OUT/"development_truth.json").read_bytes())
    records = library()
    masks = [g["mask"] for g in truth if g["family"]=="present_gen"]
    blind, reproduced = cases(records, masks)
    assert reproduced == truth
    catalog = [p for p in records if p.witness not in {"LEV","DOUAI182"}]
    assert len(catalog)==3549
    predictions = []
    for query, mask in zip(blind, (g["mask"] for g in truth), strict=True):
        predictions.append(lock(catalog, inverse(query["id"]), query["prefix"], min(3,mask["length"])))
    commitment = save("oracle_prefix_lock.json", predictions)
    counts, details = defaultdict(Counter), []
    for pred, g in zip(predictions, truth, strict=True):
        c = counts[g["family"]]
        c["offers"] += 1
        no = pred["candidates"]
        c["empty_prefix"] += no is None
        c["no_location"] += no == 0
        valid = g["family"].startswith("present") or g["family"]=="variant"
        expected_work = "PS" if g["witness"] in {"BNF774","DOUAI182"} else g["witness"]
        c["unique_work"] += pred["work"] is not None
        c["correct_work"] += valid and pred["work"]==expected_work
        exact = pred["location"]==[g["witness"],g["address"],g["offset"]] and valid
        addr = valid and pred["address"]==g["address"]
        c["unique_passage"] += pred["address"] is not None
        c["correct_passage"] += addr
        c["unique_offset"] += pred["location"] is not None
        c["correct_exact"] += exact
        key = inverse(g["id"])
        definite = []
        for i, x in enumerate(pred["letters"]):
            dec = ROWS[key[g["next_signs"][i]]]
            ok = x==g["truth"][i] and dec==x
            definite.append(ok)
            c["letter_slots"] += 1
            c["forecast"] += x is not None
            c["right_forecast"] += x==g["truth"][i]
            c["verified_letter"] += ok
            c["verified_at_correct_passage"] += ok and addr
            c["verified_with_offset_tie"] += ok and no is not None and no>1
        words = sum(tuple(span) in pred["word_spans"] and all(definite[slice(*span)]) for span in g["complete_word_spans"])
        c["word_opportunities"] += len(g["complete_word_spans"])
        c["verified_words"] += words
        c["verified_words_at_correct_passage"] += words if addr else 0
        c["offers_correct_passage_verified_letter"] += addr and any(definite)
        details.append(dict(id=g["id"],family=g["family"],address=g["address"],available_words=len(g["complete_word_spans"]),
                            verified_letters=sum(definite),verified_words=words,correct_passage=addr))
    save("oracle_summary.json", dict(prediction_sha256=commitment, counts=counts, offers=details))
    for f, c in counts.items():
        print(f, dict(c))


if __name__ == "__main__":
    main()
