"""Post-grade custodian-only check of the Book IV construction. Pure in-memory input.

Caller verifies authenticated r02, committed grade and custodian identity before
passing its already-preserved seed. This module cannot open the vault, issue
randomness, or write output. It returns only digests and comparison counts.
"""
from collections import Counter
from hashlib import sha256
import hmac
import json
from random import Random

from tools.audit_e2388 import ALPHA, Document, flags


def digest_of(value):
    return sha256(serial(value)).hexdigest()


def serial(value):
    return (json.dumps(value, ensure_ascii=True, separators=(",",":"), sort_keys=True)+"\n").encode()


def verify(seed, pool, prior, geometry, references, trigram_weights, catalog_rows, disclosed):
    """pool rows are (witness, original address, folded words); no inputs exported."""
    if set(disclosed) != {"train","prefix","future","oracle","truth"}:
        raise ValueError("Complete previously disclosed phases required")
    catalog = [Document.make(*r) for r in catalog_rows]
    archive = [Document.make(w,w,a,words) for w,a,words in pool]
    old = {p["address"] for p in prior}
    used = {d.body for d in archive if d.address.split("/",1)[1] in old}
    fitting = []
    tests = {"GEN":[],"EXO":[],"LEV":[]}
    for d in archive:
        address = d.address.split("/",1)[1]
        if d.work not in tests or address in old or len(d.body)<16:
            continue
        chapter = int(address.split(".")[1])
        if chapter >= 17:
            tests[d.work].append(d)
        elif d.work != "LEV":
            fitting.append(d)
    masks = [p["mask"] for p in prior if p["family"]=="present_gen"]
    train_masks = [p["mask"] for p in geometry if p["split"]=="train"]
    if (len(masks), len(train_masks)) != (24,127):
        raise ValueError("wrong geometry")
    checks, mismatches = Counter(), Counter()
    computed = {phase:{} for phase in disclosed}

    def select(options, widths, *domain):
        rank = sorted(options, key=lambda d: mac(*domain,d.address.split("/",1)[1]))
        selected = []
        for d in rank:
            if d.body not in used and len(d.body)>=widths[len(selected)]:
                used.add(d.body)
                selected.append(d)
                if len(selected)==len(widths):
                    return selected
        raise ValueError("insufficient unused bodies")

    def mac(*domain):
        return hmac.new(seed, serial(domain), sha256).digest()

    def choice(length,*domain):
        return int.from_bytes(mac(*domain),"big") % length

    def compare(label,a,b):
        checks[label] += 1
        if a != b:
            mismatches[label] += 1

    for book in ("GEN","EXO"):
        block = mac(book,"opaque-block").hex()
        permuted = sorted(ALPHA,key=lambda ch:mac(book,"alphabet",ch))
        replacement = dict(zip(permuted,ALPHA,strict=True))

        def render(text, kind, row):
            signs = []
            for j,c in enumerate(text):
                col = choice(6,book,"column",kind,row,j)
                value = ("eaesuo"[col] if kind=="wrong"
                         else {("y",0):"i",("k",3):"b",("f",4):"s"}.get((c,col),c))
                signs.append(replacement[value])
            return "".join(signs)

        def slice_at(d,width,kind,i):
            start = choice(len(d.body)-width+1,book,"offset",kind,i)
            return start, d.body[start:start+width]

        key = dict(zip(ALPHA,permuted,strict=True))
        computed["oracle"][block] = key
        compare("key", key, disclosed["oracle"][block])
        chosen = select(fitting,list(map(len, train_masks)),book,"fit")
        lines = []
        for i,(m,d) in enumerate(zip(train_masks,chosen,strict=True)):
            _,raw = slice_at(d,len(m),"fit",i)
            signs = render(raw,"fit",i)
            lines.append([c if mask=="1" else None for mask,c in zip(m,signs,strict=True)])
        computed["train"][block] = lines
        for expected,actual in zip(lines,disclosed["train"][block],strict=True):
            compare("fit_line",expected,actual)
        fitting_bodies = [d.body for d in chosen]
        for phase in ("truth","prefix","future"):
            computed[phase][block] = {}
        for kind in ("present","absent","wrong","artificial"):
            if kind != "artificial":
                docs = select(tests["LEV" if kind=="absent" else book],
                              [len(m["mask"]) for m in masks],book,kind)
            else:
                docs = [None]*24
            for i,(m,d) in enumerate(zip(masks,docs,strict=True)):
                width = len(m["mask"])
                if d is None:
                    rnd = Random(int.from_bytes(mac(book,kind,"chain",i),"big"))
                    text,offset = "ar",0
                    while len(text)<width:
                        x,y = [ALPHA.index(ch) for ch in text[-2:]]
                        text += rnd.choices(ALPHA,weights=trigram_weights[x][y])[0]
                    text = text[:width]
                else:
                    offset,text = slice_at(d,width,kind,i)
                take,n = m["start"],m["length"]
                # Check the archived accounting independently against its bitmap.
                # The start of an all-zero mask follows the archived integer origin.
                runs = [(len(run),m["mask"].find(run)) for run in m["mask"].split("0") if run]
                longest = max((r[0] for r in runs),default=0)
                compare("mask_length",longest,n)
                if longest:
                    compare("mask_origin",m["mask"].find("1"*longest),take)
                end = take+n
                middle = max(take,end-3)
                encoded = render(text,kind,i)
                token = mac(book,"opaque-offer",kind,i).hex()
                place = [d.witness,d.address,offset+take] if d else None
                raw = text[take:end]
                answer = dict(book=book,kind=kind,address=d.address if d else None,location=place,
                              truth=text[middle:end],plaintext_stretch=raw,
                              spans=[list(s) for s in sorted(d.whole_words(offset+middle,end-middle))] if d else [],
                              flags=flags(raw,place,catalog,references,fitting_bodies))
                for phase,payload in [("prefix",dict(prefix=encoded[take:middle],future_slots=end-middle)),
                                      ("future",encoded[middle:end]),("truth",answer)]:
                    computed[phase][block][token] = payload
                    compare(phase,payload,disclosed[phase][block][token])
                compare("selected_fit_overlap",answer["flags"]["in_fit"],
                        disclosed["truth"][block][token]["flags"]["in_fit"])
    digests = {k:digest_of(data) for k,data in computed.items()}
    for k,digest in digests.items():
        compare("phase_commitment",digest,digest_of(disclosed[k]))
    return dict(checks=dict(checks),differences=dict(mismatches),phase_sha256=digests)
