"""Independent E2367 replay from dictionary rows and the published control readings."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import unicodedata
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"literature/raw/STOLFI_SBJ"


def load_panel():
    docs={r["file"]:r for r in json.loads((META/"opportunity_metadata.json").read_bytes())}
    idx={r["file"]:r for r in json.loads((META/"eligible_dictionary_index.json").read_bytes())}
    blacklist=set(json.loads((META/"standard_clue_characters.json").read_bytes())["characters"])
    for key,d in docs.items():
        if idx[key]["stage"]==0:
            blacklist.update(n for v in d["rows"] for n in v["ch"])
    parts={}
    for key in sorted(docs):
        if idx[key]["stage"]!=2:
            continue
        ident=key[:-5]+"1.dic"
        groups=[]
        for row in docs[ident]["rows"]:
            if not groups or row["left"]>prev["left"] or row["right"]<prev["right"]:
                groups.append([])
            groups[-1].append(row["ch"][0])
            prev=row
        adjacent=[list(pair) for seg in groups for pair in zip(seg,seg[1:])]
        if adjacent!=[v["ch"] for v in docs[key]["rows"]]:
            raise ValueError("Incorrect padding-based boundary reconstruction")
        parts[ident]=(idx[key],groups)
    return parts,blacklist


def independent_windows(parts,field,mode):
    with ZipFile(ROOT/"literature/raw/UNIHAN_17/Unihan.zip") as archive:
        readings={}
        for line in archive.read("Unihan_Readings.txt").decode().splitlines():
            if "\t"+field+"\t" in line:
                cp,_,s=line.split("\t")
                readings[int(cp[2:],16)]="".join(c for c in unicodedata.normalize("NFD",s.split()[0].lower()) if "a"<=c<="z")
    windows={}
    for entry,(meta,groups) in parts.items():
        for g,chars in enumerate(groups):
            sounds=[readings[c] for c in chars]
            if meta["split"]=="validation" and mode=="shift":
                sounds=sounds[1:]+sounds[:1]
            if meta["split"]=="validation" and mode=="shuffle":
                sounds=[s for _,s in sorted((sha256(("E2367|%s|%d|%d"%(entry,g,i)).encode()).hexdigest(),s)
                                           for i,s in enumerate(sounds))]
            word="".join(sounds)
            for i in range(len(sounds)):
                c=int(F(2*i+1,2)*F(len(word)+1,len(sounds)+1)+F(1,2))
                windows[entry,g,i]=("."*18+word+"."*18)[c:c+36]
    return windows


def longest(x,y):
    for size in (5,4,3,2):
        for a in range(17-size,21):
            fragment=x[a:a+size]
            if fragment.isascii() and fragment.isalpha() and fragment.islower():
                if fragment in y[17-size:20+size]:
                    return size
    return 0


def avg(seq):
    seq=list(seq)
    return sum(seq,F(0))/len(seq)


def replay(parts,blacklist,windows):
    observed=[]
    anchors=[]
    for file,(meta,groups) in parts.items():
        for gap,seq in enumerate(groups):
            for pos,ch in enumerate(seq):
                mirror=len(seq)-1-pos
                if abs(mirror-pos)<=2 or ch==seq[mirror] or ch in blacklist:
                    continue
                env={seq[k] for k in (pos-1,pos+1) if 0<=k<len(seq)}
                row=(ch,env,seq[mirror],meta["folio"],file,gap,pos,windows[file,gap,pos],windows[file,gap,mirror])
                (anchors if meta["split"]=="train" else observed).append(row)
    scores={}
    for ch,env,other,leaf,file,gap,pos,local,wrong in observed:
        evidence=defaultdict(list)
        for ch2,env2,other2,src,*tail in anchors:
            if ch==ch2 and not env.intersection(env2) and other!=other2:
                x,y=tail[-2:]
                evidence[src].append(longest(x,local)+longest(y,wrong)-longest(x,wrong)-longest(y,local))
        if evidence:
            d=avg(avg(v) for v in evidence.values())
            scores[leaf,file,gap,pos]=d
    if len(scores)!=24:
        raise ValueError("Panel size mismatch")
    collapse={k:F(1+(v>0)-(v<0),2) for k,v in scores.items()}
    for _ in range(3):
        grouped=defaultdict(list)
        for k,v in collapse.items():
            grouped[k[:-1]].append(v)
        collapse={k:avg(v) for k,v in grouped.items()}
    leaves={k[0]:v for k,v in collapse.items()}
    omissions={k:avg(v for j,v in leaves.items() if k!=j) for k in leaves}
    overall=avg(leaves.values())
    support=3*overall>=2 and all(2*v>=1 for v in leaves.values()) and sum(2*v>1 for v in leaves.values())>=4 and all(5*v>=3 for v in omissions.values())
    return scores,leaves,omissions,overall,support


def verify(produced, audited):
    scores,leaves,omissions,overall,support=audited
    by_id={(f,g,p):v for (l,f,g,p),v in scores.items()}
    if by_id!={(r["entry"],r["gap"],r["position"]):F(r["margin"]) for r in produced["rows"]}:
        raise ValueError("Case margins disagree")
    if leaves!={k:F(v) for k,v in produced["leaves"].items()}:
        raise ValueError("Physical group means disagree")
    if omissions!={k:F(v) for k,v in produced["omissions"].items()}:
        raise ValueError("Group omissions disagree")
    if F(produced["overall"])!=overall or produced["support"]!=support:
        raise ValueError("Independent verdict differs")


if __name__=="__main__":
    actual=json.loads((ROOT/"results/E2367/calibration.json").read_bytes())
    parts,blacklist=load_panel()
    for key,values in actual.items():
        field,mode=key.split("_")
        verify(values,replay(parts,blacklist,independent_windows(parts,field,mode)))
    print("Six control panels independently reproduced including all 144 margins and group omissions.")
