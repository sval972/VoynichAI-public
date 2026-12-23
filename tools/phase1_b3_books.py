"""Render a single assigned book and measure both masks. No input selection by feature."""
from collections import deque
from hashlib import sha256
from itertools import groupby
import json
import os
from pathlib import Path
from random import Random
import re
from statistics import mean
import subprocess
from time import monotonic

from src.statistics.campaign_books import observation,ordered_pages,seed_for
from src.statistics.campaign_generators import ROOT,Naibbe,check,script_line,timm_layout_class
from src.statistics.campaign_rivals import CoordinateCode,Grille
from tools.campaign_known_book import measure
from tools.phase1_latin_capacity import geometry
from tools.phase1_novel_opportunity import count


def canonical(obj):
    return (json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def timm_book(seed,setting,folder,practice):
    m=json.loads((ROOT/"results/E026/v1/manifest.json").read_bytes())
    old,=[p for p in m["processes"] if p["name"]=="primary_19"]
    cmd=old["command"][:]
    check(Path(cmd[0]),m["toolchain"][Path(cmd[0]).as_posix()])
    classes=Path(cmd[cmd.index("-cp")+1])
    pins={ROOT/p:h for p,h in m["artifacts"].items() if p.startswith("data/processed/E026/v1/primary/classes/")}
    assert pins and set(classes.rglob("*.class"))==set(pins)
    for p,h in pins.items():check(p,h)
    overlay=timm_layout_class(m,classes)
    cmd[cmd.index("-cp")+1]=str(overlay)+os.pathsep+str(classes)
    config=ROOT/"results/E026/v1/primary_19/conf.properties"
    check(config,m["artifacts"][config.relative_to(ROOT).as_posix()])
    value=config.read_text(encoding="utf8")
    coords=[];roles=[]
    for p in ordered_pages():
        for i in range(1,p["maximum"]+1):
            last=i==p["maximum"]
            coords.append((p["page"],i))
            roles.append(str(int(i==1 or i in p["starts"])+2*int(last or i in p["ends"])+4*last))
    changes={"method.random.pseudo.seed":1+seed%9999,"text.lines_to_create":len(coords)+1,
             "method.morph.reuse_last.probability":setting}
    if practice:changes["text.initial_line"]="daiin ol daiin"
    for key,x in changes.items():
        value,n=re.subn("^"+re.escape(key)+"=.*$",key+"="+str(x),value,flags=re.M)
        assert n==1
    folder.mkdir(exist_ok=False)
    (folder/"generate").mkdir()
    (folder/"conf.properties").write_text(value,encoding="utf8")
    cmd[1:1]=["-Xmx128m","-XX:ActiveProcessorCount=1","-XX:+UseSerialGC","-Dcampaign.roles="+"".join(roles)]
    start=monotonic()
    from tools.phase1_b3_limits import java_run
    java=java_run(cmd,folder)
    lines=[s.split() for s in (folder/"generate/generated_text.txt").read_text(encoding="utf8").splitlines()
           if s.strip() and not s.startswith("#")]
    assert len(lines)==len(coords)+1
    return dict(zip(coords,lines[1:],strict=True)),dict(java=java,child_wall=monotonic()-start)


def render(family,setting,seed,stocks,folder,practice):
    if family=="timm":return timm_book(seed,setting,folder,practice)
    enc=Naibbe(seed) if family=="naibbe" else None
    if enc:enc.env["RESPACING"]=setting[1]
    grille=Grille(seed) if family=="grille" else None
    code=CoordinateCode()
    rng=Random(seed)
    book={};used={}
    for page,lines in groupby(geometry(),key=lambda x:x[0]):
        buffer=deque()
        if grille:grille.new_page()
        stock=() if grille else stocks[page]
        pos=0;last=None
        for _,ordinal,width in lines:
            row=[];n=0
            while n<width:
                if grille:
                    for _ in range(500):
                        word=grille.draw()
                        if setting=="allow" or word!=last:break
                    else:raise ValueError("grille stalled")
                    last=word
                elif enc:
                    if not buffer:
                        batch=[];size=0
                        while size<55:
                            if pos>=len(stock):raise ValueError("source window exhausted")
                            batch.append(stock[pos]);pos+=1
                            size+=len(batch[-1])+(len(batch)>1)
                        e=enc.env
                        generated=e["encrypt_naibbe"](e["clean_line"](" ".join(batch)),enc.tables,enc.mapping,use_78=setting[0]==78)
                        buffer.extend(e["respace_line"](" ".join(generated),e["SPACE_REMOVAL_RATE"]).split())
                    word=buffer.popleft()
                else:
                    if pos>=len(stock):raise ValueError("source window exhausted")
                    w=stock[pos];pos+=1
                    word,=code.line(w) if family=="coordinate" else script_line(w,family,rng)
                assert word
                n+=len(word)+bool(row);row.append(word)
            book[page,ordinal]=row
            if grille:grille.end_line()
        used[page]=pos
    return book,dict(consumed=used)


def measures(book,w):
    v=measure(book,w)
    groups=count(observation(book,w)[0]);rates={}
    for g,c in groups.items():
        gain,n=v["group_sums"][g][14]
        assert n==c["novel_junctions"] and (n or gain==0)
        rates[g]=gain/c["words"]
    original=dict(statistics=v["statistics"],omissions=v["omissions"])
    revised=dict(statistics={**v["statistics"],14:mean(rates.values())},
                 omissions=[{**om,14:mean(a for g,a in rates.items() if seed_for("uncertainty",g)%4!=i)}
                            for i,om in enumerate(v["omissions"])])
    assert len(v["omissions"])==4
    support={k:v[k] for k in ("lines","groups","openings","predictive_support")}
    return {k:{**row,**support} for k,row in (("original",original),("joint",revised))}


def calculate(family,setting,seed,stocks,folder,practice):
    book,details=render(family,setting,seed,stocks,folder,practice)
    h=sha256(canonical([[p,i,words] for (p,i),words in book.items()])).hexdigest()
    return dict(book=h,details=details,profiles={w:measures(book,w) for w in ("IT","ZL")})
