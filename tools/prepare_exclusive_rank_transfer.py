from pathlib import Path
import gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[1]


def prepare(name):
    base=ROOT/"results/preparation/20261123_exclusive_rank"/name
    base.mkdir(parents=True,exist_ok=True)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split={}
    for g,c in enumerate("hijklmnopqrstuvw"):
        group="f"+str(g+1)
        page=group+"r"
        split[group]=dict(pages=[page],split="train")
        for i,(fg_stem,x,y,ending) in enumerate((("aa","A","B","zz"),("bb","C","D","yy"))):
            k=page+"."+str(i+1)
            stem=c*3+fg_stem
            fg=[stem+x,stem+y]
            if name=="transfer":
                eva=[stem+"x",stem+ending]
            else:
                eva=[c*3+"j"+c*3,c*3+"k"+c*4]
            ledger.append(dict(key=[page,k],group=group,disposition="ACCEPT",words=fg))
            for v in frames:
                frames[v].append(dict(page=page,locus=k,group=group,text=" ".join(eva)))
    # Separate literal loci and held stems for each two-witness comparison.
    for g,c in enumerate("ABCDEFGHIJKLMNOP"):
        group="f"+str(g+1)
        page=group+"r"
        for v_index,v in enumerate(frames):
            for j,(fg_tail,x,y,ending) in enumerate((("aa","A","B","zz"),("bb","C","D","yy"))):
                key=page+"."+str(10+4*v_index+j)
                stem=c*3+fg_tail
                fg=[stem+x,stem+y]
                eva=[stem+"x",stem+ending] if name=="transfer" else [c*3+"j"+c*3,c*3+"k"+c*4]
                ledger.append(dict(key=[page,key],group=group,disposition="ACCEPT",words=fg))
                frames[v].append(dict(page=page,locus=key,group=group,text=" ".join(eva)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=f) for v,f in frames.items()})
    hashes=[]
    for i,(n,obj) in enumerate(zip(("ledger.gz","profile.gz","split.json"),(ledger,profile,split))):
        d=json.dumps(obj,sort_keys=True).encode()
        data=gzip.compress(d,mtime=0) if i<2 else d
        (base/n).write_bytes(data)
        hashes.append(hashlib.sha256(d if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))


if __name__=="__main__":
    for name in ("transfer","different"):prepare(name)
