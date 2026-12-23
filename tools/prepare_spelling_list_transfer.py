"""Full-size separate ledgers for favorable, adverse and immobile list teachers."""
from pathlib import Path
import gzip,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import run_spelling_list_transfer as runner


def create(name):
    base=Path(runner.PREP)/name;base.mkdir(parents=True,exist_ok=False);(base/"qualification").mkdir()
    groups=["invent"+chr(97+i) for i in range(17)]
    grant=dict(groups=groups,pages=[g+s for g in groups for s in ("r","v")])
    split={g:dict(split="validation",pages=[g+"r",g+"v"]) for g in groups}
    runner.save(base/"grant.json",grant);runner.save(base/"split.json",split)
    table={};sources={}
    roots=["h"+chr(97+i//26)+chr(97+i%26)+"p" for i in range(34)]
    for root in roots:
        suffixes="a" if name=="forced" else "abcd"
        table[root]=[root+("b" if name=="adverse" else "a")]
        for s in suffixes:table[root+s]=[root+s]
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    mp=base/"map.json.gz"
    packet=dict(role="INVENTED_PARAMETER_LISTS",result=dict(shared=dict(assignment=dict(lists=table))))
    mp.write_bytes(gzip.compress(json.dumps(packet).encode(),mtime=0))
    for view in runner.VIEWS:
        records,words,glyphs=runner.GEOMETRY[view]
        extra=words-4*records
        width,long=divmod(glyphs-18*records-1,extra-1)
        used=0;payload=[]
        for i in range(records):
            g=groups[i%17];page=g+("r" if i//17%2==0 else "v")
            root=roots[i%34]
            seq=[root,root+"a",root,root+"a"]
            for _ in range(extra//records+int(i<extra%records)):
                seq.append("q" if used==0 else "z"*(width+int(used<=long)));used+=1
            for j,w in enumerate(seq,1):
                q=w.startswith("q");letters=list(w[int(q):]);tag=str(i) if i<300 else view+str(i)
                row=dict(source_index=i+1,locus=page+"."+tag,index=j,page=page,group=g,base=letters,
                         role="invented",q=q,y=False,excluded=not letters,analysis_role="validation")
                payload.append(json.dumps(row,separators=(",",":")).encode()+b"\n")
        assert used==extra
        p=base/(view+".gz");p.write_bytes(gzip.compress(b"".join(payload),mtime=0));sources[p.as_posix()]=sha(p)
    spec=dict(owned=True,grant=(base/"grant.json").as_posix(),split=(base/"split.json").as_posix(),
              map=mp.as_posix(),map_sha256=sha(mp),sources=sources,out=(base/"qualification").as_posix(),
              target=roots[0],expected_labels=table[roots[0]],invented_expected=dict(favored="GAIN",adverse="LOSS",forced="TRAIN_MOBILITY_GATE")[name],
              bindings={p.as_posix():sha(p) for p in (base/"grant.json",base/"split.json")})
    runner.save(base/"spec.json",spec)


if __name__=="__main__":
    for name in ("favored","adverse","forced"):create(name)
