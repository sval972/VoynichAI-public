"""Owned SQLite controls with protected sentinels and opposed third-witness results."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import gzip,json,sqlite3,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import run_fsg_dictionary as run
from src.corpus import ivtff
from src.statistics import dictionary_transport


def prepare(variant):
    root=Path(run.OWN)/variant;root.mkdir(parents=True,exist_ok=True)
    dbp=root/"test.sqlite3";assert not dbp.exists()
    db=sqlite3.connect(dbp)
    db.execute("CREATE TABLE loci (source_id TEXT,locus_id TEXT,transcriber TEXT,page TEXT,folio_group TEXT,split TEXT,alphabet TEXT,locus_type TEXT,eligible INTEGER,record_json TEXT,PRIMARY KEY(source_id,locus_id,transcriber))")
    split={};records=[];books={v:defaultdict(Counter) for v in ("ZL_EVA","IT_EVA")}
    for i in range(679):
        g=f"f{3+i%43}";pg=g+"r";number=i//43+1;locus=f"{pg}.{number}"
        split[g]=dict(split="train",pages=[pg])
        stem=f"h{i%43:02}u";j=i//43%3
        a,b=stem+"x"*j,stem+"x"*(j+1)
        edges={}
        for v,limit in (("ZL_EVA",371),("IT_EVA",390)):
            c=books[v][g]
            if i<limit:
                edges[v]=[[a,b,1]];c[a,b]+=1
            else:edges[v]=[]
        records.append(dict(key=[pg,locus],group=g,edges=edges,words={"ZL_EVA":2,"IT_EVA":2}))
        one,two=(a.upper(),b.upper()) if variant=="same" else (f"H{i:03}",f"H{i:03}Q")
        text="ZERO."+one+"."+two
        row=dict(source_id="FG",source_sha256=run.study.SOURCE_SHA,alphabet="FSG-",format_version="2.0",
                 page=pg,folio_group=g,split="train",locus_number=number,locus_id=locus,locator="+",
                 locus_type="P0",transcriber=None,source_line_start=i+3,source_line_end=i+3,raw_source_lines=f"<{locus},+P0>"+text,
                 raw_text=text,invalid_locus=False,line_analysis_exclusions=["not_eva_witness"],**ivtff.text_view(text))
        db.execute("INSERT INTO loci VALUES(?,?,?,?,?,?,?,?,?,?)",("FG",locus,"",pg,g,"train","FSG-","P0",0,json.dumps(row)))
    split["f200"]=dict(split="test",pages=["f200r"])
    db.execute("INSERT INTO loci VALUES(?,?,?,?,?,?,?,?,?,?)",("FG","f200r.1","","f200r","f200","test","FSG-","P0",0,"DO NOT DECODE"))
    db.commit();db.close()
    grouped={v:{g:[[x,y,n] for (x,y),n in sorted(c.items())] for g,c in b.items()} for v,b in books.items()}
    p=root/"source.json.gz";data=dict(role="DERIVED_TRAIN_MIXED_DICTIONARIES",records=records,
        provenance=dict(edge_tables_sha256=dictionary_transport.signature(grouped)),scoped_split={g:s for g,s in split.items() if s["split"]=="train"})
    with p.open("xb") as f:f.write(gzip.compress(run.encode(data),mtime=0))
    layout=root/"split.json";run.write(layout,split)
    run.write(root/"spec.json",dict(db=dbp.as_posix(),source=p.as_posix(),split=layout.as_posix(),out=(root/"output").as_posix(),
        split_sha=sha256(layout.read_bytes()).hexdigest(),source_sha=sha256(p.read_bytes()).hexdigest(),bindings={},
        expected="THREE_READING_EXCLUSION" if variant=="same" else "FSG_MATCHED_CONTRAST"))


if __name__=="__main__":
    for variant in ("same","distinct"):prepare(variant)
