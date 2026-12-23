"""Finite substitution of the *output* alphabet. Custody and solver run separately."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
from time import process_time
import csv
import json
import os
import random
import runpy
import secrets
import shutil
import sys
import xml.etree.ElementTree as ET


ROOT = Path.cwd()
SOURCE = ROOT / "data/raw/LR007_naibbe/v2_sources"
CSV = SOURCE / "10_references__naibbe_tables.csv"
WRITER = SOURCE / "07_naibbe_v2.py"
VIT = ROOT / "literature/raw/ENTRY_AND_COLUMN_20261201/vitruvius.xml"
OUT = ROOT / "results/preparation/naibbe_finite_recovery"
PRIVATE = ROOT / "tmp/naibbe_finite_custody"
HANDLES = "ABCDEFGHIJKLMNOPQRST"


def checked(path, hexhash):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == hexhash
    return data


def write(path, obj):
    data = (json.dumps(obj, sort_keys=True, indent=1) + "\n").encode()
    if path.exists():
        assert path.read_bytes() == data
    else:
        path.write_bytes(data)


def load(path):
    return json.loads(path.read_bytes())


def stocks():
    raw = checked(CSV, "4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec")
    g = {r["code"]:r["glyphs"] for r in csv.DictReader(raw.decode("utf-8-sig").splitlines())}
    assert len(g) == 414
    unigram = {v for k,v in g.items() if k.startswith("unigram_")}
    prefixes = {k:v for k,v in g.items() if k.startswith("prefix_")}
    suffixes = {k:v for k,v in g.items() if k.startswith("suffix_")}
    multiplicities = Counter(a+b for a,b in product(prefixes.values(),suffixes.values()))
    ordinary = unigram | {w for w,c in multiplicities.items() if c == 1}
    # The approved earlier 78-card proof bounds the only exercisable fuse to "my".
    fused = ordinary | {a+b for k,a in prefixes.items() if k.endswith("_m")
                         for j,b in suffixes.items() if j.endswith("_y")}
    return ordinary, fused


def atoms(stock):
    def decomposable(word):
        stops = {0}
        for end in range(1,len(word)+1):
            if any(word[k:end] in stock for k in stops if k or end<len(word)):
                stops.add(end)
        return len(word) in stops
    return {word for word in stock if not decomposable(word)}


def translate(word, key):
    return "".join(key[x] for x in word)


def inventory():
    ordinary, fused = stocks()
    rows = {}
    for mode,stock in [("ordinary",ordinary),("with_fuse",fused)]:
        irreducible = atoms(stock)
        counts = Counter("".join(irreducible))
        assert set(counts) == set("".join(stock))
        # Distinct total counts are an invariant of every global automorphism.
        classes = defaultdict(list)
        for letter,v in counts.items(): classes[v].append(letter)
        ties = [sorted(c) for c in classes.values() if len(c)>1]
        autos=[]
        for choice in product(*(permutations(c) for c in ties)):
            key = {x:x for x in counts}
            for c,d in zip(ties,choice):key.update(zip(c,d))
            if all(translate(w,key) in irreducible for w in irreducible):
                autos.append(key)
        # Independent construction: accept words in increasing length, make
        # only the already established atoms available for segmentation.
        basis=set()
        for w in sorted(stock,key=lambda x:(len(x),x)):
            ok=[True]+[False]*len(w)
            for e in range(1,len(w)+1):
                ok[e]=any(ok[b] and w[b:e] in basis for b in range(e))
            if not ok[-1]:basis.add(w)
        assert basis==irreducible
        rows[mode]=dict(emissions=sorted(stock),atoms=sorted(irreducible),counts=counts,automorphisms=autos)
        print(mode,len(stock),len(irreducible),len(autos),ties)
    write(OUT/"codebooks.json",rows)
    assert atoms({"a","ab","aba","abab"})=={"a","ab"}


def author_module():
    checked(WRITER, "8a28fc7677a9a117ad79e8060b42059eb17069bea58d82ccf7ef1f0747ea06b7")
    refs=PRIVATE/"references"
    refs.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(CSV,refs/"naibbe_tables.csv")
    os.chdir(PRIVATE)
    try:
        return runpy.run_path(str(WRITER),run_name="greshko_external_control")
    finally:
        os.chdir(ROOT)


def emissions(book, limit, m):
    checked(VIT,"05dcb1b88a1be9ed81806babf96301cae06a601d855f52adfbf2e55a16bd1786")
    root=ET.parse(VIT)
    b=root.find(".//{*}div[@subtype='book'][@n='%d']"%book)
    p=b.find(".//{*}div[@subtype='chapter'][@n='1']//{*}p")
    text=m["clean_line"]("".join(p.itertext()))
    assert len(text)>=limit and set(text[:limit])<=set("abcdefghilmnopqrstuvxyz")
    random.seed("Naibbe finite 20261203:"+str(book))
    return m["encrypt_naibbe"](text[:limit],m["naibbe_tables"],m["placeholder_to_glyph"],use_78=True)


def wrong_control(words):
    count=Counter("".join(words))
    for a,b in combinations(sorted(count,key=lambda x:(-count[x],x)),2):
        net=[w.count(a)-w.count(b) for w in words]
        for i,j in combinations(range(len(words)),2):
            if net[i] and net[i]==-net[j]:
                alt=words.copy()
                for k in (i,j):alt[k]=alt[k].translate(str.maketrans(a+b,b+a))
                assert Counter("".join(alt))==count and list(map(len,alt))==list(map(len,words))
                return alt
    raise ValueError("no exercised matched control")


def custody():
    m=author_module()
    letters=sorted(set("".join(stocks()[1])))
    assert len(letters)==len(HANDLES)
    keypath=PRIVATE/"secret.json"
    if not keypath.exists():
        perm=list(HANDLES)
        secrets.SystemRandom().shuffle(perm)
        write(keypath,dict(zip(letters,perm)))
    key=load(keypath)
    words=[translate(w,key) for w in emissions(1,180,m)]
    write(OUT/"training.json",dict(short=sorted(words[:12]),full=sorted(words),control=sorted(wrong_control(words)),
                                    key_commit=sha256(keypath.read_bytes()).hexdigest()))


def pattern(w):
    d={}
    return tuple(d.setdefault(c,len(d)) for c in w)


class SearchCap(Exception):
    pass


def solve(words, stock, time_cap):
    start=process_time()
    alphabet=set("".join(stock))
    shape=defaultdict(list)
    for w in sorted(stock):shape[pattern(w)].append(w)
    constraints=[]
    for w in sorted(set(words)):
        letters=list(dict.fromkeys(w))
        idx=[w.index(x) for x in letters]
        choices=[tuple(can[j] for j in idx) for can in shape[pattern(w)]]
        constraints.append((letters,choices))
    seen=set("".join(words))
    def one(domains,cs):
        while True:
            if process_time()-start>time_cap:raise SearchCap()
            units=[next(iter(d)) for d in domains.values() if len(d)==1]
            if len(set(units))!=len(units):return None
            flag=False
            fixed=set(units)
            for x,d in domains.items():
                if len(d)>1:
                    v=d-fixed
                    if not v:return None
                    if v!=d:domains[x]=v;flag=True
            nxt=[]
            for letters,opts in cs:
                local=[domains[x] for x in letters]
                keep=[o for o in opts if all(a in d for a,d in zip(o,local))]
                if not keep:return None
                for x,column in zip(letters,zip(*keep)):
                    v=set(column)
                    if domains[x]!=v:domains[x]=v;flag=True
                nxt.append((letters,keep))
            cs=nxt
            if not flag:break
        to_split=[x for x in seen if len(domains[x])>1]
        if not to_split:
            def complete(key):
                unused=[x for x in HANDLES if x not in key]
                if not unused:return key
                remaining=alphabet-set(key.values())
                x=min(unused,key=lambda k:(len(domains[k]&remaining),k))
                for a in sorted(domains[x]&remaining):
                    end=complete({**key,x:a})
                    if end is not None:return end
                return None
            return complete({x:next(iter(domains[x])) for x in seen})
        x=min(to_split,key=lambda a:(len(domains[a]),a))
        for a in sorted(domains[x]):
            end=one({**domains,x:{a}},cs)
            if end is not None:return end
        return None
    domains={x:alphabet.copy() for x in HANDLES}
    out=dict(n=len(words),types=len(set(words)),seen=sorted(seen),witnesses=[],forced={},ambiguous=[],unknown=[])
    def record(key):
        assert set(key)==set(HANDLES) and set(key.values())==alphabet
        assert all(translate(w,key) in stock for w in words)
        if key not in out["witnesses"]:out["witnesses"].append(key)
    try:
        base=one(domains.copy(),constraints)
        out["status"]="inconsistent" if base is None else "feasible"
        if base is not None:
            record(base)
            for x in HANDLES:
                if any(k[x]!=base[x] for k in out["witnesses"]):out["ambiguous"].append(x);continue
                other=one({**domains,x:alphabet-{base[x]}},constraints)
                if other:
                    record(other)
                    out["ambiguous"].append(x)
                else:out["forced"][x]=base[x]
    except SearchCap:
        out["status"]=out.get("status","unknown")+";cap"
    out["unknown"]=sorted(set(HANDLES)-set(out["ambiguous"])-set(out["forced"]))
    out["cpu"]=round(process_time()-start,3)
    return out


def calibrate():
    data=load(OUT/"training.json")
    stock=stocks()[1]
    for panel in ("short","full","control"):
        path=OUT/(panel+"_fit.json")
        assert not path.exists()
        row=solve(data[panel],stock,60)
        write(path,row)
        print(panel,row["status"],len(row["seen"]),len(row["forced"]),len(row["ambiguous"]),row["cpu"],flush=True)


def grade():
    fits={p:load(OUT/(p+"_fit.json")) for p in ("short","full","control")}
    training=load(OUT/"training.json")
    secret=PRIVATE/"secret.json"
    assert sha256(secret.read_bytes()).hexdigest()==training["key_commit"]
    key=load(secret)
    m=author_module()
    result={}
    for b in (2,3):
        plain=emissions(b,96,m)
        for case in ("short","full","control"):
            row=fits[case]; word_counts=Counter(); type_counts=Counter(); details=[]
            for can in plain:
                obs=translate(can,key)
                if row["status"]=="inconsistent":status="codebook rejected"
                elif set(obs)<=set(row["forced"]):
                    status="correct" if translate(obs,row["forced"])==can else "wrong"
                elif set(obs)&set(row["ambiguous"]):status="ambiguous"
                else:status="unresolved"
                scope="seen" if obs in training[case] else "unseen"
                word_counts[scope+" "+status]+=1
                if not any(r["observed"]==obs for r in details):type_counts[scope+" "+status]+=1
                details.append(dict(observed=obs,canonical=can,status=status,scope=scope))
            result[str(b)+"-"+case]=dict(counts=word_counts,type_counts=type_counts,details=details)
    write(OUT/"held_grades.json",result)
    write(OUT/"revealed_key.json",key)
    print({k:v["counts"] for k,v in result.items()})


if __name__=="__main__":
    {"inventory":inventory,"custody":custody,"calibrate":calibrate,"grade":grade}[sys.argv[1]]()
