"""Bounded answer-side corpus/lexical crosswalk. No outcome score."""
import gzip
import json
from collections import Counter,defaultdict
from pathlib import Path
from tools.abbr_direction_custody import fontenay,french,sample,form,digest,dump
from tools.new_stem_expansion import units

SRC=Path("literature/sources/new_stem_lexical")
PRIVATE=Path("tmp/new_stem_expansion_custody")
OUT=Path("results/feasibility/new_stem_expansion")
FOCUS={"Fontenay":{"filius","terra","terris","deo","inter","ante","omni"},
       "BnF24432":{"bien","biens","bon","chien","ton","pour","vous"}}

def lexicon(coll):
    forms=defaultdict(set)
    if coll=="Fontenay":
        for p in sorted(SRC.glob("*.conllu")):
            for line in p.read_text(encoding="utf8").splitlines():
                v=line.split("\t")
                if len(v)==10 and v[0].isdigit():
                    forms[v[1]].add((v[2],v[3]))
    else:
        for line in (SRC/"bfmgold_bfmgoldlem2022.tsv").read_text(encoding="utf8").splitlines():
            lemma,tag,ss=line.split("\t")
            for s in ss.split("|"):
                forms[s].add((lemma,tag))
    return forms


def readerows(coll):
    extract=fontenay if coll=="Fontenay" else french
    docs,_,_=extract()
    runs=sample(docs)
    arr=[]
    for ri,(g,r) in enumerate(runs):
        words=[(form(p,0),form(p,1)) for p in r]
        for j in range(2,len(r)-2):
            env=tuple(w[0] for w in words[j-2:j]+words[j+1:j+3])
            ctx=" ".join(w[1] for w in words[j-2:j+3])
            arr.append((g, (ri,j), *words[j], ctx,env))
    counts=Counter(a[-1] for a in arr)
    return [v[:-1] for v in arr if counts[v[-1]]==1]


def links(coll):
    rows=json.load(gzip.open(PRIVATE/(coll+".json.gz")))
    return {(v["group"],"".join(v["short"]),"".join(v["full"])):set(
        "".join(c["units"]) for p in v["candidate_sites"] for c in p["all_same_length_written_alternatives"])
            for v in rows}


def wordset(coll):
    docs=readerows(coll)
    keys=lexicon(coll)
    pool=links(coll)
    def good(s):
        return len({k for k,pos in keys.get(s,[])})==1
    focused={k:v for k,v in pool.items() if k[2] in FOCUS[coll] and good(k[2])}
    freq=Counter()
    fit_lemmas=Counter()
    for g,ij,a,b,ctx in docs:
        if (g,a,b) in focused:
            fs={f for f in focused[g,a,b] if good(f)}
            if len(fs)>3:freq[g,b]+=1
        if a!=b and good(b):
            fit_lemmas[next(iter(keys[b]))[0]]+=1
    print(coll,'usable query folio/lexeme',ascii(freq))
    print('fit',ascii(fit_lemmas.most_common(55)))
    return docs,keys,focused

if __name__=="__main__":
    for name in FOCUS:wordset(name)
