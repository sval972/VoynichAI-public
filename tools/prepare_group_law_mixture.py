"""Rehearse the complete two-parent archive and 1,672 synthetic page files."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import run_group_law_mixture as runner, check_causal_spelling_lists as first
from src.statistics import group_law_archive as study


def write(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(raw)
    return sha256(raw).hexdigest()


def prepare():
    root=Path(runner.OWN);prev=Path("results/preparation/20261123_causal_spelling_lists/rehearsal")
    edbytes=(prev/"output/producer_output.json.gz").read_bytes()
    e=json.loads(gzip.decompress(edbytes))
    sim=(prev/"output/producer_generated.jsonl.gz").read_bytes()
    assert e["role"]=="INVENTED_CAUSAL_GENERATION"
    raw=gzip.decompress(sim);cohorts=defaultdict(dict)
    for line in raw.splitlines():
        t=json.loads(line)
        if t["model"]=="LEX":cohorts[t["view"],t["group"]][t["cohort"]]=t["records"]
    p=dict(views={},source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,
           raw_frames_preserved=True,original_MS_first_words_omitted=True)
    pages={};prefix=runner.OWN+"/generation/"
    for v,(nr,nw,ng) in zip(study.VIEWS,study.EXPECTED,strict=True):
        records=first.rows(nr,nw,ng,"lexical")
        view=e["views"][v];frames=[];book={};groups=defaultdict(list)
        for (l,role,span,wd),r in zip(e["identities"][v],records,strict=True):
            g=r["group"];ws=list(r["words"])
            assert sha256(study.encode(ws)).hexdigest()==wd
            row=dict(locus=l,page=r["page"],group=g,fold=r["fold"],start=role["source_line_start"],
                     text=" ".join(ws),source_word_indices=list(range(1,len(ws)+1)))
            frames.append(row);groups[g].append(row)
        for g,rs in groups.items():
            f=view["fits"][str(rs[0]["fold"])]
            stock={w for x in f["structure"] for r in groups[x] for w in r["text"].split()}
            pg=[r["page"] for r in rs]
            def moment(seqs):
                c=study.counts(seqs,pg,stock,False);ds=c["den"];ns=c["num"]
                return [ds[5],ds[0],ns[0],ds[1],ns[1],ns[2],ds[4],ns[4]]
            b=dict(observed=moment([r["text"].split() for r in rs]),generation={"PAGE":[]},words=[])
            for r in rs:
                for j,w in enumerate(r["text"].split()):
                    b["words"].append(dict(locus=r["locus"],position=j,width=len(w),unfamiliar=w not in stock,
                                           scores=[-10.,-10.,-10.,-10.]))
            for j in range(19):
                seq=cohorts[v,g][j];texts=[" ".join(line) for line in seq]
                key=f"{v}/{g}/PAGE/{j}";name=prefix+key+".json.gz"
                data=study.encode(texts)+b"\n"
                h=write(Path(name),gzip.compress(data,mtime=0))
                pages[name]=h
                b["generation"]["PAGE"].append(dict(moments=moment(seq),sha256=sha256(data).hexdigest(),
                                                    output=dict(key=key,sha256=h)))
            book[g]=b
        p["views"][v]=dict(frames=frames,book=book)
    parents=[(root/name).as_posix() for name in ("profile.json.gz","edit.json.gz","generated.jsonl.gz")]
    hashes=[write(Path(parents[0]),gzip.compress(study.encode(p),mtime=0)),write(Path(parents[1]),edbytes),sha256(raw).hexdigest()]
    write(Path(parents[2]),sim)
    meta=[(root/name).as_posix() for name in ("split.json","folds.json")]
    mh=[write(Path(n),(prev/Path(n).name).read_bytes()) for n in meta]
    write(root/"spec.json",study.encode(dict(out=runner.OWN+"/output",parents=parents,hashes=hashes,meta=meta,
        meta_hashes=mh,pages=pages,page_prefix=prefix,bindings={})))
    print(len(pages),"invented PAGE files",flush=True)


if __name__=="__main__":prepare()
