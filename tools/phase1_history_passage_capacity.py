"""Address/width projection for histories. No letter identity is exported or scored."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import unicodedata
from lxml import html

ROOT=Path("literature/raw/RECURRENCE_HISTORIES")
OLD=Path("results/preparation/20261128_return_distance/source_counts.json")
BODIES=Path("results/preparation/phase1/latin_capacity/bodies.json")
OUT=Path("results/preparation/phase1/history_key_capacity.json")
PLAN=(480,144,144)  # 768 letters; 480 as in E223, two equally sized suffixes
FORWARD={"Livy","Sallust","Caesar","Tacitus","Machiavelli","Guicciardini"}


def normalized_width(text):
    return sum('a'<=c<='z' for c in unicodedata.normalize("NFKD",text.lower().replace("œ","oe").replace("æ","ae")))


def forward_masks(body):
    body=re.sub(r"<(table|sup|blockquote|ul|ol)\b[^>]*>.*?</\1>"," ",body,flags=re.S|re.I)
    ps=[]
    for p in re.finditer(r'<p data-cap="(\d+)"(?:\s[^>]*)?>(.*?)</p>',body,re.S):
        s=unescape(re.sub("<[^>]+>","",p[2]))
        if len(s.split())<20: continue
        s=unicodedata.normalize("NFD",s.lower().replace("æ","ae").replace("œ","oe"))
        widths=[len(w) for w in re.findall("[a-z]+","".join(c for c in s if not unicodedata.combining(c)))]
        ps.append((int(p[1]),widths))
    ps=ps[2:-2]
    n=sum(len(w) for _,w in ps)//512
    k=min(n,8)
    mask={}; pos=0
    selected={(2*i+1)*n//(2*k) for i in range(k)}
    for idx,widths in ps:
        spans=[]; off=0
        for size in widths:
            if pos//512 in selected: spans.append((off,off+size))
            pos+=1;off+=size
        if spans:mask[idx]=(off,spans)
    return k,mask


def capacity(receipt, old, bodies):
    name=receipt["author"]
    raw=(ROOT/(name+".html")).read_bytes()
    assert sha256(raw).hexdigest()==receipt["sha256"]
    count=iter(range(100000))
    marked=re.sub(r"<p(?=[\s>])",lambda _:f'<p data-cap="{next(count)}"',raw.decode())
    body=marked.split('id="mw-content-text"',1)[1].split('class="printfooter"',1)[0]
    forward_n,forward=forward_masks(body) if name in FORWARD else (0,{})
    main=html.fromstring(marked).xpath('//*[@id="mw-content-text"]')[0]
    for node in main.xpath('.//table|.//sup|.//style|.//script|.//aside|.//blockquote|.//ol|.//ul|.//nav|.//*[@class="pagenum"]|.//*[contains(@class,"ws-noexport")]'):
        node.drop_tree()
    chapters={}
    lower=upper=None
    if name in bodies and name!="overlap":
        sections=list(re.finditer(r"<h[23][^>]*>.*?</h[23]>",body,re.S))
        assert len(sections)==bodies[name]["source_units"]
        for p in re.finditer(r'<p data-cap="(\d+)"',body):
            chapters[int(p[1])]=bisect_right([m.start() for m in sections],p.start())
        a,b,_=bodies[name]["runs"][bodies[name]["longest_index"]]
        lower,upper=int(a),int(b)
    ps=[]
    for p in main.xpath(".//p"):
        if p.xpath('./ancestor::*[contains(@class,"reference") or contains(@class,"noprint")]'): continue
        if any(i.get("lang","").split("-")[0] not in ("",receipt["language"]) for i in p.iter()): continue
        s=p.text_content()
        if re.search('[«»“”„"]',s) or s.count(" ")<20: continue
        n=normalized_width(s)
        if n>=96:
            ps.append((int(p.get("data-cap")),n,bool(p.xpath(".//q|.//blockquote"))))
    ps=ps[2:-2]
    slots,unique,taken=old[name]
    assert sum(n//96 for _,n,_ in ps)==slots
    # The previous selection addresses were not saved. Exactly (slots-unique)
    # items disappeared before rank selection. Bound each possible original rank.
    used=set()
    for i in range(taken):
        rank=(2*i+1)*unique//(2*taken)
        used.update(range(rank,rank+slots-unique+1))
    at=0; counts=Counter(); gaps=[]
    for idx,n,quote in ps:
        mask=bytearray(n); counts["admitted_body_letters"]+=n
        for j in range(n//96):
            if at+j in used: mask[96*j:96*j+96]=bytes([1])*96
        at+=n//96
        counts["after_recurrence_envelope"]+=mask.count(0)
        if idx in forward:
            width,spans=forward[idx]
            for lo,hi in (spans if width==n else [(0,n)]):
                mask[lo:hi]=bytes([1])*(hi-lo)
        counts["after_forward_blocks"]+=mask.count(0)
        if quote or (lower is not None and lower<=chapters.get(idx,-1)<=upper):mask[:]=bytes([1])*n
        counts["clear_letters"]+=mask.count(0)
        gaps.extend((idx,m.start(),m.end()) for m in re.finditer(b"\x00+",mask))
    def pack(widths):
        accepted=[];building=[]
        for idx,left,right in gaps:
            while left+widths[len(building)]<=right:
                width=widths[len(building)]
                building.append((idx,left,left+width));left+=width
                if len(building)==len(widths):
                    accepted.append(building);building=[]
        return accepted
    triples=pack(PLAN)
    return dict(language=receipt["language"],role=receipt["partition"],paragraphs=len(ps),prior_windows=taken,
                possible_prior_window_addresses=len(used),forward_512_word_blocks=forward_n,
                dry_run_excluded_chapters=[lower,upper] if lower is not None else [],counts=counts,
                largest_clear_span=max((r-l for _,l,r in gaps),default=0),prefix_capacity=len(pack([480])),
                suffix_capacity=len(pack([144])),complete_disjoint_triples=len(triples),triples=triples)


if __name__=="__main__":
    receipts=json.loads((ROOT/"receipt.json").read_bytes())
    old=json.loads(OLD.read_bytes()); bodies=json.loads(BODIES.read_bytes())
    data={r["author"]:capacity(r,old,bodies) for r in receipts}
    raw=json.dumps(data,sort_keys=True,indent=2).encode()+b"\n"
    if OUT.exists():assert OUT.read_bytes()==raw
    else:OUT.write_bytes(raw)
    for a,v in data.items():
        print(a,v["counts"]["clear_letters"],v["prefix_capacity"],v["suffix_capacity"],v["complete_disjoint_triples"],v["largest_clear_span"])
