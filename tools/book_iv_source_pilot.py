"""Historical development only. Keep source identification separate from continuation grading."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import gzip
import json
import random
import re

from tools.fontenay_opportunities import clean_xml, expanded, text
from tools.second_sign_calibration import ALPHABET, TABLES, fold, ordered_geometry, reference

OUT = Path("results/feasibility/book_iv_source")
PS = Path("literature/sources/psautierims")
COLUMNS = json.loads(TABLES.read_bytes())


def digest(value):
    return sha256(value.encode()).digest()


def save(name, obj):
    raw = (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    p = OUT / name
    if p.exists():
        assert p.read_bytes() == raw, name
    else:
        p.write_bytes(raw)
    return sha256(raw).hexdigest()


@dataclass
class Passage:
    witness: str
    address: str
    words: list

    @property
    def body(self):
        return "".join(self.words)


def library():
    records = []
    for book in ("GEN", "EXO", "LEV"):
        path = Path(f"results/E055/v1/Latin_{book}_tokens.jsonl.gz")
        manifest = json.loads(Path("results/E055/report_artifact_manifest.json").read_bytes())
        assert sha256(path.read_bytes()).hexdigest() == manifest["hashes"][path.as_posix()]
        for line in gzip.open(path, "rt", encoding="utf8"):
            verse = json.loads(line)
            # Exclude a whole verse if lexical content is missing. Never close a gap.
            tokens = [t for t in verse["tokens"] if t["kind"] == "word"]
            if tokens and all(t["eligible"] and fold(t["surface"]) for t in tokens):
                records.append(Passage(book, verse["verse_id"], [fold(t["surface"]) for t in tokens]))
    path = Path("data/raw/campaign_known_inputs/pg227.txt")
    assert sha256(path.read_bytes()).hexdigest() == "2620ba82c00964d1a1f0458c8cf171946f158a06de0d0e764594170602c4c7b8"
    book = ""
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        heading = re.fullmatch(r"LIBER ([MDCLXVI]+)\.?", line.strip())
        if heading:
            book = heading[1]
        elif book == "I" and fold(line) and line.strip() not in ("AENEIDOS", "PUBLI VERGILI MARONIS"):
            words = [w for token in line.split() if (w := fold(token))]
            records.append(Passage("AENEID", f"I.line{n}", words))
    psalms = [t for t in clean_xml(PS / "PsautierIMS-w.xml").iter("TEI") if t.find(".//body") is not None]
    assert len(psalms) == 48
    for doc, name in zip(psalms[:3], ("BNF774", "BNF765", "DOUAI182"), strict=True):
        addr, verses, bad = None, defaultdict(list), set()
        for node in doc.find(".//body").iter():
            if node.tag == "milestone" and node.get("unit") == "vers":
                addr = node.get("n")
            elif node.tag == "w" and addr:
                s = expanded(node)
                if not fold(s) or "?" in s or any(c.tag in {"supplied","gap","unclear","surplus","sic","del"} for c in node.iter()):
                    bad.add(addr)
                verses[addr].append(fold(s))
        for addr, words in verses.items():
            if addr not in bad:
                records.append(Passage(name, "PS" + addr, words))
    return records


def pattern(s):
    renaming = {}
    return bytes(renaming.setdefault(c, len(renaming)) for c in s)


def spectrum(s):
    return bytes(sorted(Counter(s).values()))


ALLOWED = {c: sorted({fold(col[COLUMNS["row"].index(c)])[1] for col in COLUMNS["iv"]}) for c in ALPHABET}


@lru_cache(maxsize=100000)
def variants(s):
    return tuple("".join(row) for row in product(*(ALLOWED[c] for c in s)))


def mask_panel():
    rows = ordered_geometry()
    geometry, ranked = [], []
    for split, g, page, line, mask in rows:
        runs = [(k, len(list(span))) for k, span in groupby(mask)]
        n = max([v for ok, v in runs if ok] or [0])
        start = mask.index(True) if n else 0
        if n:
            start = "".join("1" if c else "0" for c in mask).index("1"*n)
        rec = dict(split=split,leaf=g,side=page,line=line,mask="".join(map(str,map(int,mask))),start=start,length=n)
        geometry.append(rec)
        if split == "validation":
            ranked.append(rec)
    by_hash = sorted(ranked, key=lambda r:digest(f"mask|{r['side']}|{r['line']}"))
    best = sorted(by_hash, key=lambda r:-r["length"])[:12]
    return geometry, best + [r for r in by_hash if r not in best][:12]


def crypt(clear, salt, family):
    table = COLUMNS["iii" if family == "wrong_carrier" else "iv"]
    blinded = dict(zip(sorted(ALPHABET,key=lambda c:digest(salt+c)),ALPHABET,strict=True))
    obs = []
    for j,c in enumerate(clear):
        column = int.from_bytes(digest(f"{salt}/column/{j}"), "big") % len(table)
        obs.append(blinded[fold(table[column][COLUMNS["row"].index(c)])[1]])
    return "".join(obs)


def cases(records, masks):
    blind, key = [], []
    rng = random.Random(20261130)
    charmodel = None
    for family, witness in (("present_gen","GEN"),("present_epic","AENEID"),("present_psalm","BNF774"),
                            ("variant","DOUAI182"),("absent_natural","LEV"),("artificial","EXO"),("wrong_carrier","EXO")):
        options = [p for p in records if p.witness==witness and len(p.body)>=11
                   and (witness not in ("GEN","EXO","LEV") or int(p.address.split(".")[1])>=17)]
        options.sort(key=lambda p:digest(f"select/{family}/{p.address}"))
        for i,(p,m) in enumerate(zip(options,masks)):
            salt = digest(f"pilot/{family}/{i}").hex()
            span = len(m["mask"])
            off = int.from_bytes(digest(salt+"/off"),"big") % (len(p.body)-span+1)
            raw = p.body[off:off+span]
            if family=="artificial":
                if charmodel is None:
                    import numpy as np
                    charmodel = np.exp2(reference()[2])
                raw = "ar"
                for _ in range(span-2):
                    a,b = map(ALPHABET.index,raw[-2:])
                    raw += rng.choices(ALPHABET,weights=charmodel[a,b],k=1)[0]
            observed = crypt(raw,salt,family)
            start, n = m["start"], m["length"]
            k = max(0,n-3)
            offset = off+start
            blind.append(dict(id=salt,prefix=observed[start:start+k]))
            ends = []
            pos = -offset-k
            for w in p.words if family!="artificial" else []:
                if pos>=0 and pos+len(w)<=n-k:
                    ends.append([pos,pos+len(w)])
                pos += len(w)
            key.append(dict(id=salt,family=family,witness=witness,address=p.address,offset=offset,
                            mask=m,truth=raw[start+k:start+n],next_signs=observed[start+k:start+n],
                            complete_word_spans=ends))
    return blind,key


def index_candidates(library, requests):
    # Every offset is searched, including those lacking a full continuation.
    # At each offset count a single candidate per observed pattern, even when
    # several permitted column choices yield the same pattern.
    queries = defaultdict(set)
    for r in requests:
        if r["prefix"]:
            queries[len(r["prefix"])].add(pattern(r["prefix"]))
    matches = {method: {} for method in ("printed","literal","histogram")}
    stats = {}
    for k, wanted in sorted(queries.items()):
        exact_counts = Counter()
        surfaces = set()
        frequencies = {spectrum(p) for p in wanted}
        def put(method,pat,location):
            address=library[location[0]].address
            rec=matches[method].setdefault(pat,[0,[],address])
            rec[0]+=1
            if address!=rec[2]:
                rec[2]=None
            if rec[0]==1:
                rec[1].append(location)
        for j,p in enumerate(library):
            body=p.body
            for offset in range(len(body)-k+1):
                piece=body[offset:offset+k]
                surfaces.add(piece)
                pat=pattern(piece)
                exact_counts[pat]+=1
                if pat in wanted:
                    put("literal",pat,(j,offset))
                hist=spectrum(pat)
                if hist in frequencies:
                    put("histogram",hist,(j,offset))
                pats={pattern(s) for s in variants(piece)} if any(c in piece for c in "ykf") else (pat,)
                for projected in pats:
                    if projected in wanted:
                        put("printed",projected,(j,offset))
        stats[k]=dict(offsets=sum(exact_counts.values()),literal_surfaces=len(surfaces),
                      patterns=len(exact_counts),singleton_offsets=sum(v==1 for v in exact_counts.values()))
    return matches,stats


def lock(library,requests,matches):
    predictions=[]
    for r in requests:
        prefix=r["prefix"]
        methods={}
        for method in matches:
            pat=spectrum(prefix) if method=="histogram" else pattern(prefix)
            n,locations,address=matches[method].get(pat,[0,[],None])
            row=dict(count=n if prefix else None,call="abstain")
            if prefix and n and address is not None:
                row.update(call="exact" if n==1 else "shared_address",address=address)
                if n==1:
                    j,offset=locations[0]
                    p=library[j]
                    row.update(witness=p.witness,offset=offset,expected=p.body[offset+len(prefix):offset+len(prefix)+3])
                    if method!="histogram":
                        piece=p.body[offset:offset+len(prefix)]
                        possible=variants(piece) if method=="printed" else [piece]
                        maps=[dict(zip(prefix,s)) for s in possible if pattern(s)==pat]
                        # A decoded sign can denote an exceptional row even
                        # when its underlying printed letter is identified.
                        row["key"]={x:next(iter(vals)) for x in set(prefix)
                                    if len(vals:={c for d in maps for c in ALPHABET if d[x] in
                                                (ALLOWED[c] if method=="printed" else (c,))})==1}
            methods[method]=row
        predictions.append(dict(id=r["id"],methods=methods))
    return predictions


def grade(predictions, truth):
    scores=defaultdict(Counter)
    for prediction,g in zip(predictions,truth,strict=True):
        assert prediction["id"]==g["id"]
        for method,r in prediction["methods"].items():
            c=scores[method+"/"+g["family"]]
            c["cases"]+=1
            c["continuation_positions"]+=len(g["truth"])
            c["whole_words_available"]+=len(g["complete_word_spans"])
            if r["call"]=="abstain":
                c["abstain"]+=1
                continue
            correct_address=(g["family"] not in ("absent_natural","artificial","wrong_carrier") and r["address"]==g["address"])
            c["correct_address" if correct_address else "false_admission"]+=1
            if r["call"]=="shared_address":
                c["shared_only"]+=1
                continue
            c["correct_exact_witness_offset" if correct_address and
              (r["witness"],r["offset"])==(g["witness"],g["offset"]) else "unverified_or_wrong_exact"]+=1
            for j,(sign,y) in enumerate(zip(g["next_signs"],g["truth"],strict=True)):
                x=r.get("key",{}).get(sign)
                if x:
                    c["correct_mapping" if x==y else "wrong_mapping"]+=1
                if j<len(r["expected"]):
                    c["source_forecast_correct" if r["expected"][j]==y else "source_forecast_wrong"]+=1
            for a,b in g["complete_word_spans"]:
                if correct_address and r["expected"][a:b]==g["truth"][a:b] and all(
                    r.get("key",{}).get(g["next_signs"][j])==g["truth"][j] for j in range(a,b)):
                    c["verified_whole_words"]+=1
    return scores


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    geometry,masks=mask_panel()
    assert [(len(rs),sum(len(x["mask"]) for x in rs),sum(x["mask"].count("1") for x in rs))
            for split in ("train","validation") if (rs:=[x for x in geometry if x["split"]==split])] == [(127,760,696),(152,930,865)]
    save("mask.json",geometry)
    records=library()
    catalog=[p for p in records if p.witness not in ("LEV","DOUAI182")]
    blind,truth=cases(records,masks)
    matches,offsets=index_candidates(catalog,blind)
    predictions=lock(catalog,blind,matches)
    commitment=save("prefix_decisions.json",predictions)
    save("development_truth.json",truth)
    result=dict(decision_sha256=commitment,offsets=offsets,scores=grade(predictions,truth),
                units=Counter(p.witness for p in catalog),letters=Counter({w:sum(len(p.body) for p in catalog if p.witness==w)
                    for w in {p.witness for p in catalog}}),duplicate_entire_units=sum(n-1 for n in Counter(p.body for p in catalog).values()))
    save("pilot.json",result)
    print(result["offsets"],dict(result["scores"]["printed/present_gen"]))


if __name__=="__main__":
    main()
