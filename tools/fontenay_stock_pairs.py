"""Paired historical stock-width bounds for a preselected panel of Fontenay charters."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import unicodedata as ud
from tools.check_three_stock import replay
from tools.fontenay_pair_text import render
from tools.fontenay_opportunities import admission,clean_xml,SRC,ID
from tools.three_stock_bounds import fit

OUT=Path("results/feasibility/fontenay_stock")


def graphemes(text):
    """A literal edition base plus its combining marks. Punctuation-like signs in w are units."""
    clusters=[]
    for char in ud.normalize("NFD",text.lower()):
        if char.isspace():return ()
        if ud.category(char).startswith("M"):
            if not clusters:return ()
            clusters[-1]+=char
        else:clusters.append(char)
    return tuple(clusters)


def hash_order(s):
    return sha256(s.encode("utf8")).digest(),s


def source():
    path=SRC/"Fontenay-w.xml"
    assert sha256(path.read_bytes()).hexdigest()=="f0a882f78b149c6f099d67061acc87dee77f29790d2ee9393bd0755ec467038e"
    docs={t.find(".//body//pb").get("facs"):t for t in clean_xml(path).iter("TEI")
          if t.find(".//body") is not None}
    selected=sorted(docs,key=lambda p:hash_order("font-stock-1"+p))[:8]
    roster={}
    sites={}
    cases=[]
    for page in selected:
        t=docs[page]
        eligible={r[2] for rows in admission(t,True).values() for r in rows}
        rows=[]
        total=0
        for w in t.find(".//body").iter("w"):
            total+=1
            loc=w.get(ID)
            if loc not in eligible:continue
            dip,exp=(graphemes(render(w,arm)) for arm in ("abbr","expan"))
            if not dip or not exp:continue
            marked=w.find(".//abbr") is not None
            rows.append((loc,dip,exp,marked))
            if marked and not any(r[0]==page for r in cases):
                cases.append([page,loc,render(w,"abbr"),render(w,"expan")])
        sites[page]=rows
        roster[page]=dict(total=total,eligible=len(eligible),kept=len(rows),
                          explicit=sum(r[-1] for r in rows),different=sum(r[1]!=r[2] for r in rows))
    symbols=sorted({g for rs in sites.values() for _,a,b,_ in rs for word in (a,b) for g in word})
    encoding={g:chr(0xe000+i) for i,g in enumerate(symbols)}
    pairs={page:[("".join(encoding[g] for g in a),"".join(encoding[g] for g in b)) for _,a,b,_ in rows]
           for page,rows in sites.items()}
    return pairs,dict(roster=roster,examples=cases,codebook=encoding)


def subset(pool):
    a,b=map(Counter,zip(*pool))
    n=min(len(a),len(b))
    bylen=defaultdict(lambda:[[],[]])
    for i,c in enumerate((a,b)):
        for w in c:bylen[len(w)][i].append(w)
    match=[[],[]]
    for length,(x,y) in sorted(bylen.items()):
        n_len=min(len(x),len(y))
        for i,z in enumerate((x,y)):match[i].extend(sorted(z,key=hash_order)[:n_len])
    return {"paired":(a,b),"types":tuple(Counter(sorted(c,key=hash_order)[:n]) for c in (a,b)),
            "length_types":tuple(Counter(ws) for ws in match)}


def certificate(counts):
    identity=sha256(json.dumps(sorted(counts.items()),separators=(",",":")).encode()).hexdigest()
    path=OUT/(identity+".json.gz")
    if path.exists():c=json.loads(gzip.decompress(path.read_bytes()))
    else:
        c=fit(counts)
        assert replay(c)
        raw=gzip.compress(json.dumps(c,separators=(",",":")).encode(),mtime=0)
        assert sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())+len(raw)<300*1024**2
        tmp=path.with_suffix(".partial")
        tmp.write_bytes(raw);tmp.replace(path)
        c=json.loads(gzip.decompress(raw))
    assert dict(zip(c["words"],c["counts"]))==dict(counts) and replay(c)
    return dict(types=len(counts),tokens=sum(counts.values()),mean_length=sum(len(w)*n for w,n in counts.items())/sum(counts.values()),
                lower=c["lower"]["0"],upper=c["upper"],file=path.name,sha256=sha256(path.read_bytes()).hexdigest())


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    pairs,report=source()
    report["fits"]={}
    trials=subset([pair for rows in pairs.values() for pair in rows])
    for page,rows in pairs.items():trials[page]=tuple(map(Counter,zip(*rows)))
    for name,(dip,exp) in trials.items():
        a,b=certificate(dip),certificate(exp)
        report["fits"][name]=dict(diplomatic=a,expanded=b,
                                  difference=[a["lower"]-b["upper"],a["upper"]-b["lower"]])
        print(name, a["lower"],a["upper"],b["lower"],b["upper"],flush=True)
    (OUT/"comparison.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":main()
