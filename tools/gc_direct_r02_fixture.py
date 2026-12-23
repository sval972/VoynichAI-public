"""Invented IVTFF and SQLite controls. Never open a project corpus or E349 here."""
from copy import deepcopy
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys

from src.corpus.ivtff import parse_ivtff
from tools import gc_direct_r02 as g

FIELDS=("text_without_comments","inline_annotations","flags","boundaries","invalid_locus")
RID="phase1-direct-gc-caption-methods-r02"


def parsed(body,locator="@"):
    blob=b"#=IVTFF v101 2.0\n<f200r>\n<f200r.1,"+locator.encode()+b"Lz>"+body+b"\n"
    return parse_ivtff(blob.decode("ascii"),"GC",sha256(blob).hexdigest())[0][0]


def grade(row):
    return g.screen(*[row[k] for k in ("text_without_comments","inline_annotations","flags","boundaries")])


def parser_cases():
    pairs=[("a","clear"),("w","clear"),("aA","clear"),("@149;","clear"),("Z@149;","clear"),("a.a","boundary"),
           ("a,a","boundary"),("a<->b","boundary"),("a<~>b","boundary"),("a<%>","annotation"),("a<$>","annotation"),
           ("[a:b]","uncertain"),("{ab}","uncertain"),("?","uncertain"),("a \t b","clear"),(".a","boundary"),
           ("a.","boundary"),(",a","boundary"),("a,","boundary"),("@12;","unsupported"),("@148;","unsupported"),
           ("@167;","unsupported"),("@167;@167;","unsupported"),("@149;@149;","clear"),("@255;","clear"),
           ("@256;","unsupported"),("a<!02:13>","clear"),("a<!other>","annotation"),("","empty")]
    pairs +=[(x,"clear") for x in sorted(g.old.LOW)]
    pairs +=[("@%03d;"%n,"clear" if n in g.old.HIGH and n!=167 else "unsupported") for n in range(128,256)]
    pairs +=[(x,"unsupported") for x in ("0","O",")","=")]
    out=[]
    for body,want in dict(pairs).items():
        row=parsed(body.encode("ascii"))
        status,profile=grade(row)
        g.need(status==want and row["invalid_locus"] is False)
        out.append(dict(body=body,**{k:row[k] for k in FIELDS},status=status,profile=profile))
    for body in (b"a",b"?"):
        r=parsed(body,"!")
        g.need(r["invalid_locus"] is True)
        out.append(dict(body=body.decode(),header_locator="!",**{k:r[k] for k in FIELDS}))
    try:
        parsed(bytes([149]))
    except UnicodeDecodeError:
        out.append(dict(raw_byte=149,rejected="ASCII decode before parser"))
    else:
        raise ValueError("raw byte admitted")
    g.need(grade(parsed(b"@149;@149;"))==("clear",(2,)))
    for ann in (None,{},3,"!04:15"):
        g.need(g.screen("a",ann,[],[])==("annotation",()))
    g.need(g.screen("a",[],["unexpected"],[])==("flags",()))
    g.need(g.screen("a",[],[],["uncertain"])==("boundary",()))
    g.need(g.screen("a",[],{},[])==("malformed",()))
    return out


def configs(root):
    return root/"experiments/gc_direct_r02_config.json"


def inputs(root):
    # Refuse caller error before creating invented source fixtures.
    g.need(root.resolve().parent.name=="tmp" and root.name.startswith("invented_gc_"))
    c=json.loads(configs(root).read_bytes())
    fake=root/"invented"
    fake.mkdir()
    c["docs"]={}
    for w in ("IT","ZL","GC"):
        path=fake/(w+".txt");path.write_bytes(("Invented source "+w).encode())
        c["source_paths"][w]=path.relative_to(root).as_posix()
        if w=="GC":
            c["gc"]=g.digest(path)
            c["gc_bytes"]=path.stat().st_size
        else:
            c["sources"][w]=g.digest(path)
    dbpath=fake/"test.sqlite"
    c["database_path"]="invented/test.sqlite"
    metadata=[]
    members=[];spans=[]
    with sqlite3.connect(dbpath) as db:
        db.execute("CREATE TABLE loci(source_id,page,folio_group,split,locus_type,locus_id,alphabet,record_json)")
        for (p,group),size,total in zip(c["pages"],c["sizes"],c["nominal"],strict=True):
            for j in range(total):
                l=f"{p}.{j:02d}"
                if j<size:
                    members.append([p,l])
                for w in ("IT","ZL","GC"):
                    pin=c["gc"] if w=="GC" else c["sources"][w]
                    metadata.append(dict(source=w,page=p,folio_group=group,split="train",locus_type="Lz",locus_id=l,source_sha256=pin))
                    body="aa"
                    if w=="GC":
                        if size==22:
                            body=["aa","a.b","a<b>","@167;","???","", "Ab","@149;","a","a"].__getitem__(j%10)
                            if body=="a<b>":
                                body="a<!other>"
                        if size==18:
                            body="abc"
                    elif w=="ZL" and j>=size:
                        body="b"
                    row=parsed(body.encode())
                    row.update(source_sha256=pin,source_line_start=j+1,source_line_end=j+1)
                    if w!="GC":
                        spans.append([w,p,l,j+1,j+1])
                    elif size==13 and j==0:
                        continue
                    elif size==13 and j==2:
                        row["invalid_locus"]=True
                    elif size==22 and j==8:
                        row["flags"]=["unknown"]
                    elif size==22 and j==9:
                        row["inline_annotations"]=False
                    alpha={"IT":"EvaT","ZL":"Eva-","GC":"v101"}[w]
                    for _ in range(2 if w=="GC" and size==13 and j==1 else 1):
                        db.execute("INSERT INTO loci VALUES (?,?,?,'train','Lz',?,?,?)",(w,p,group,l,alpha,json.dumps(row)))
    db.close()
    c["meta_path"]="invented/E349.jsonl.gz"
    (root/c["meta_path"]).write_bytes(gzip.compress(b"\n".join(map(g.encode,metadata)),mtime=0))
    c["meta_sha"]=g.digest(root/c["meta_path"])
    c["database"]=g.digest(dbpath)
    c["membership"]=sha256(g.encode(members)).hexdigest()
    c["source_rows"]=sha256(g.encode(sorted(spans))).hexdigest()
    configs(root).write_bytes(g.encode(c))


def reject(f):
    try:
        f()
    except (TypeError,ValueError,KeyError,PermissionError):
        return
    raise ValueError("defect accepted")


def triggers():
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE loci(source_id,page,folio_group,split,locus_type,locus_id,alphabet,record_json)")
        for field,value in (("locus_type","Cc"),("alphabet","EvaT"),("invalid_locus",True),("locator","!"),
                            ("source_line_start",None),("source_line_end","4"),("source_line_start",0),("source_line_end",1)):
            row=dict(source_sha256="pin",source_line_start=2,source_line_end=2,invalid_locus=False,locator="@",
                     alphabet="v101",locus_type="Lz")
            row[field]=value
            db.execute("DELETE FROM loci")
            db.execute("INSERT INTO loci VALUES ('GC','p','g','train',?,'p.1',?,?)",
                       (row["locus_type"],row["alphabet"],json.dumps(row)))
            g.need(g.old.address_status(db,"p","g","p.1","pin")=="unlocated")
            reject(lambda:g.old.address_status(db,"p","g","p.1","wrong_pin"))


def check(root,out):
    c=json.loads(configs(root).read_bytes())
    pa=root/"results/E9999/public"
    a=json.loads((pa/"address.json").read_bytes())
    b=json.loads((pa/"aggregate.json").read_bytes())
    g.need(a["premise"]=={"missing":1,"duplicate":1})
    g.need(out["bounds"]==g.verify(a,b,c))
    reasons={s for r in b["panels"] for s in r["reasons"]}
    g.need({"missing","unlocated","duplicate","boundary","flags","annotation","uncertain","unsupported","empty"}<=reasons)
    g.need(g.digest(pa/"aggregate.json")==out["aggregate"] and g.digest(pa/"address.json")==out["address"])
    for fault in ("extra","order","unknown","total","reason","bool","bounds","chain"):
        bad=deepcopy(b)
        r=next(r for r in bad["panels"] if r["size"]==22)
        if fault=="extra":r["word"]="!"
        if fault=="order":r["profiles"].reverse()
        if fault=="unknown":r["reasons"]["X"]=1
        if fault=="total":r["size"]=14
        if fault=="reason":
            r["reasons"]["missing"]=r["reasons"].pop("empty")
        if fault=="bool":r["lengths"][0][1]=True
        if fault=="bounds":bad["bounds"]["length"][0]+=1
        if fault=="chain":bad["address"]="0"*64
        bad["panels"].sort(key=g.encode)
        reject(lambda:g.verify(a,bad,c))
    panels=[("clear",(2,)),("empty",()),("missing",()),("clear",(1,1))]
    g.need(g.encode(g.summarize(panels))==g.encode(g.summarize(panels[::-1])))
    # Unauthorized audit reads, modified sources and active journals all refuse.
    q=(root/"invented/negative.json");q.write_bytes(b'{"x": 1}')
    reject(lambda:g.load(q,20));reject(lambda:g.load(q,2))
    g.check_files(root,c)
    reject(lambda:g.check_files(root,dict(c,meta_sha="0"*64)))
    (root/(c["database_path"]+"-wal")).write_bytes(b"fixture")
    reject(lambda:g.check_files(root,c))
    triggers()
    import subprocess
    python_code=("import sys;from pathlib import Path;sys.path.insert(0,str(Path.cwd()));"
                 "from tools.gc_direct_r02 import audit_fence;audit_fence(Path('public').absolute(),Path('ledger').absolute());"
                 "open('invented/test.sqlite','rb')")
    outcome=subprocess.run([sys.executable,"-I","-B","-c",python_code],cwd=root,capture_output=True)
    g.need(outcome.returncode!=0 and b"integrity" in outcome.stderr)


if __name__=="__main__":
    path=Path("results/preparation/gc_r02_parser.json")
    g.seal(path,parser_cases(),150000)
    print("Invented parser record sealed")

