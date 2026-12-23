"""Locate by markup alone, then decode only chapters outside the 64 excluded chapter addresses."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.parsers import expat

from tools.herbal_control_opportunity import ET,NS,file_checked,flattened,paragraph
from tools.phase1_b3_custody import store

PREP=Path("results/preparation/phase1")
words=lambda s:re.findall("[a-z]+",s.lower())


def spans(raw):
    parser=expat.ParserCreate()
    stack=[];book=page=chapter=None;out=[];fig_depth=None
    def start(tag,attrs):
        nonlocal book,page,chapter,fig_depth
        kind=attrs.get("type") if tag=="div" else None
        if kind=="book":book=attrs["n"]
        if kind=="chapter" and stack and stack[-1][1]=="book":
            chapter=dict(book=book,n=attrs.get("n"),start=parser.CurrentByteIndex,figs=[],split=False)
        if tag=="pb":
            page=attrs.get("n","")
            if chapter is not None and fig_depth is not None:chapter["split"]=True
        if tag=="figure" and chapter is not None:
            chapter["figs"].append(page);fig_depth=len(stack)
        stack.append((tag,kind))
    def end(tag):
        nonlocal chapter,book,fig_depth
        name,k=stack.pop();assert name==tag
        if tag=="figure" and fig_depth==len(stack):fig_depth=None
        if k=="chapter" and chapter is not None and stack[-1][1]=="book":
            stop=raw.index(b">",parser.CurrentByteIndex)+1
            out.append({**chapter,"stop":stop});chapter=None
        if k=="book":book=None
    parser.StartElementHandler=start;parser.EndElementHandler=end
    # Deliberately install no character-data handler. The first pass reads only
    # tag events and numerical addresses, including across omitted spans.
    parser.Parse(raw,True)
    return out


def main():
    prior=json.loads((PREP/"herbal_pairs/counts.json").read_bytes())
    join_bytes=(PREP/"herbal_pairs/joins.json").read_bytes()
    assert sha256(join_bytes).hexdigest()==prior["digests"]["custody"]
    blocked={int(e["printed"]) for g in json.loads(join_bytes) for e in g["entries"]}
    assert len(blocked)==64
    scans=json.loads(file_checked("gerard_getty_page_numbers.json","bd5f70160dfdbdf34dd70a10920dfb82e74ff7a289ea852835a095e55f2b39a8"))
    pages=defaultdict(list)
    for p in scans["pages"]:
        if str(p["pageNumber"]).isdecimal():pages[int(p["pageNumber"])].append(int(p["leafNum"]))
    raw=file_checked("gerard_A01622.xml","cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2")
    exposed=set(map(int,json.loads(Path("results/E2377/sources.json").read_bytes())))|{85,1049,1601}
    keep=[];held=defaultdict(set); titles=set()
    for span in spans(raw):
        if span["split"] or len(span["figs"])!=1:continue
        pg=span["figs"][0]
        if not pg or not pg.isdecimal() or len(pages[int(pg)])!=1:continue
        if int(pg) in blocked:
            held[span["book"]].add(int(pg));continue
        # Only after exclusion is chapter text deserialized. Preserve the original namespace.
        c=ET.fromstring(b'<x xmlns="http://www.tei-c.org/ns/1.0">'+raw[span["start"]:span["stop"]]+b"</x>")[0]
        ds=[];rs=[];heads=[]
        for div in c.findall(NS+"div"):
            if div.get("type")!="characteristic":continue
            h=flattened(div.find(NS+"head")).casefold()
            if "description" in h:
                ds.extend(t for p in div.findall(NS+"p") if (t:=paragraph(p)).strip());heads.append(h)
            if "vertue" in h:
                rs.extend(paragraph(p) for p in div.findall(NS+"p"));heads.append(h)
        if len(ds)!=1:continue
        d,r=words(ds[0]),words(" ".join(rs))
        if min(len(d),len(r))<44:continue
        fig,=c.findall(".//"+NS+"figure")
        title=tuple(flattened(n.find(NS+"head")) for n in (c,fig))
        for h in title:titles.update(words(h))
        leaf,=pages[int(pg)]
        keep.append(dict(book=span["book"],leaf=leaf,chapter=span["n"],printed=int(pg),heads=heads,title=title,d=d,r=r))
    assert sum(map(len,held.values()))==64 and len(keep)==49
    out=[]
    for row in keep:
        upper=[sum(w not in titles for w in row[t]) for t in ("d","r")]
        out.append({k:row[k] for k in ("book","leaf","chapter","printed","heads")}|dict(
            discovery=row["leaf"] in exposed,title_hash=sha256(repr(row["title"]).encode()).hexdigest(),upper_lengths=upper))
    assert len({r["title_hash"] for r in out})==49
    bounds={}
    for b in ("1","2","3"):
        known=prior["source_books"][b]-len(held[b])
        pool=[r for r in out if r["book"]==b and r["discovery"]]
        bounds[b]=dict(prior_exposed=len(pool),other_previously_passed=known,
                       upper=known+sum(min(r["upper_lengths"])>=44 for r in pool))
    record=dict(excluded=64,allowed=49,original_deny_types=529,certain_deny_types=len(titles),
                bounds=bounds,counts_only=out)
    p=PREP/"gerard_role_census";p.mkdir(exist_ok=True)
    store(p/"bounded.json",record)
    print(bounds,len(titles))


if __name__=="__main__":main()
