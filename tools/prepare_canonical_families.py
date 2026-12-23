"""Invented full-volume family graphs for the frozen certificate pipeline."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import run_canonical_families as worker


def main():
    base=Path(worker.PREP);base.mkdir(exist_ok=False);(base/"qualification").mkdir()
    views=worker.previous.VIEWS
    frames={v:[] for v in views};split={};folds={}
    for vi,v in enumerate(views):
        for i in range((682,1575)[vi]):
            g=i%43;group=f"FAKE{g:02}";page=group+"r";l=i//43
            folds[group]=g%5;split[group]=dict(split="train",pages=[page])
            if i<679:
                n=7+int(i<(4968,5023)[vi]-7*679)
                prefix="h"+chr(97+g//26)+chr(97+g%26)+"q"
                k=l%6
                words=[prefix+"x"*j for j in range(k+1,k+5)]
                if l%3==0:
                    # A shared larger component with multiple competing path constraints.
                    words+=["z"+"b"*j for j in range((g%14)+1,(g%14)+4)]
                else:words+=["ll","mm","nn"]
                words=(words+["extra"])[:n];locus="c"+str(l)
            else:
                missing=i-679;extra=(32,7653)[vi];count=(3,896)[vi]
                words=["unmatched"]*(extra//count+int(missing<extra%count));locus=v+"u"+str(l)
            frames[v].append(dict(group=group,page=page,locus=locus,fold=folds[group],start=i,text=" ".join(words),
                                  uncertainty="invented",original_first_omitted=True))
    matched,disp=worker.previous.common.match_locations(frames,split,folds)
    source=dict(source_role="DERIVED_TRAIN_RELATIVE_CONTEXT",original_frames=frames,disposition=disp,
                matched_record_digests={v:worker.previous.common.qualified.old.base.digest(rs) for v,rs in matched.items()})
    path=base/"invented.json.gz";path.write_bytes(gzip.compress(json.dumps(source,sort_keys=True).encode(),mtime=0))
    (base/"split.json").write_text(json.dumps(split),encoding="utf8")
    (base/"folds.json").write_text(json.dumps(dict(folds=folds)),encoding="utf8")
    paths={Path("tools/prepare_canonical_families.py"),Path("tests/test_canonical_families.py"),
           Path("experiments/20261123_CANONICAL_FAMILY_DECISION.md"),base/"split.json",base/"folds.json"}
    for mod in list(sys.modules.values()):
        f=getattr(mod,"__file__",None)
        if f:
            p=Path(f).resolve()
            if p.is_relative_to(ROOT) and p.is_file() and p.suffix==".py":paths.add(p.relative_to(ROOT))
    binds={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    spec=dict(owned=True,source=path.as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
              metadata=[(base/n).as_posix() for n in ("split.json","folds.json")],out=(base/"qualification").as_posix(),bindings=binds)
    (base/"spec.json").write_text(json.dumps(spec,sort_keys=True,indent=2)+"\n",encoding="utf8")
    print("invented",len(binds),path.stat().st_size)


if __name__=="__main__":main()
