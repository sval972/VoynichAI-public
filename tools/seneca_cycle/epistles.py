from collections import Counter
from lxml import etree
import unicodedata
import format_rules as prior
NS="{http://www.tei-c.org/ns/1.0}"
REASONS=("note","quote","foreign","uncertainty","gap","editorial","heading","verse","unknown","nonprose",
         "nonlatin","island","unmatched_close","nested_boundary","logical_milestone")
def need(ok,reason):
    if not ok:raise ValueError(reason)
def tag(n):
    return n.tag[len(NS):] if isinstance(n.tag,str) and n.tag.startswith(NS) else "nontei"
def disposition(n):
    t=tag(n)
    if n.get(prior.LANG,n.get("lang","lat")).lower() not in {"lat","la","latin"} or t=="foreign":return "foreign"
    if t in {"q","quote","cit"} or n.get("type")=="quotation":return "quote"
    if t=="note":return "note"
    if t in {"unclear","choice","app","rdg","lem","sic","corr"} or n.get("cert") is not None:return "uncertainty"
    if t in {"gap","space","damage","supplied"}:return "gap"
    if t in {"add","del","subst","surplus"} or prior.excluded(n):return "editorial"
    if t in {"head","label","opener","closer","salute","trailer"}:return "heading"
    if t in {"l","lg"}:return "verse"
    return None
def numbered(n):
    v=n.get("n","")
    return v.isascii() and v.isdecimal() and int(v)>0

class Widths:
    def __init__(self):
        self.breaks=Counter()
        self.strict=[];self.joined=[]
        self.p=0;self.chain=0;self.paragraphs=0;self.stack=[]
    def end_p(self):
        if self.p:self.strict.append(self.p)
        self.p=0
    def cut(self,why):
        self.breaks[why]+=1
        self.end_p()
        if self.chain:self.joined.append(self.chain)
        self.chain=0
    def text(self,s):
        for ch in s or "":
            if self.stack and ch==self.stack[-1]:
                self.stack.pop();continue
            if ch in prior.PAIRS:
                self.stack.append(prior.PAIRS[ch]);self.cut("island");continue
            if self.stack:continue
            if ch in {"»","”","]","}","⟩"}:self.cut("unmatched_close");continue
            if ch.isalpha() and "LATIN" not in unicodedata.name(ch,""):
                self.cut("nonlatin");continue
            n=len(prior.normalize(ch))
            self.p+=n;self.chain+=n
    def walk(self,n,in_p=False):
        t=tag(n);why=disposition(n)
        if why:
            self.cut(why);return
        if t in prior.LAYOUT and len(n)==0 and not (n.text or "").strip():
            if t=="milestone" and n.get("unit","") in {"book","letter","epistle","section","chapter"}:
                self.cut("logical_milestone")
            return
        if t=="p":
            need(not in_p,"nested_paragraph")
            self.paragraphs+=1;in_p=True
        elif t=="div":
            need(not in_p,"division_inside_paragraph")
            if n.get("subtype","") not in {"section","chapter","letter","epistle"}:
                self.cut("nested_boundary");return
        elif not (in_p and t in prior.INLINE and set(n.attrib)<=prior.TRANSPARENT_ATTRS):
            self.cut("unknown");return
        def chars(s):
            if in_p:self.text(s)
            elif (s or "").strip():self.cut("nonprose")
        chars(n.text)
        for child in n:
            self.walk(child,in_p)
            chars(child.tail)
        if t=="p":self.end_p()
    def finish(self):
        self.end_p()
        if self.chain:self.joined.append(self.chain)
        need(sum(self.strict)==sum(self.joined),"width_conservation")

def inspect(blob,collector=Widths):
    ident,order="phi1017.phi015.perseus-lat2",("letter","epistle")
    parser=etree.XMLParser(resolve_entities=False,no_network=True,load_dtd=False,huge_tree=False)
    root=etree.fromstring(blob,parser)
    ds=root.findall(f"./{NS}text/{NS}body/{NS}div")
    need(len(ds)==1 and ds[0].get("type")=="edition" and ds[0].get("n")=="urn:cts:latinLit:"+ident and
         ds[0].get(prior.LANG) in ("la","lat"),"edition_body")
    edition=ds[0]
    divs=list(edition.iter(NS+"div"))
    selected=next(([n for n in divs if n.get("subtype")==typ] for typ in order if any(n.get("subtype")==typ for n in divs)),[])
    need(selected and all(numbered(n) for n in selected),"no_unambiguous_numbered_literary_unit")
    units=set(selected)
    identities=set()
    for n in selected:
        parents=list(n.iterancestors())
        need(not units.intersection(parents) and not any(disposition(p) for p in parents) and all(tag(p) in {"TEI","text","body","div"} for p in parents),"obscured_or_nested_unit")
        path=tuple((p.get('subtype'),p.get('n')) for p in reversed([n]+parents) if tag(p)=="div")
        need(path not in identities,"duplicate_literary_unit")
        identities.add(path)
    # A regular body paragraph in an unrecognized structural peer invalidates completeness.
    for n in edition.iter(NS+"p"):
        anc=list(n.iterancestors())
        if not any(p in units for p in anc) and not any(disposition(p) for p in [n,*anc]):
            need(False,"ordinary_paragraph_outside_units")
    units_read=[];strict=[];joined=[];counts=Counter();ps=0
    for n in selected:
        w=collector();w.walk(n);w.finish();units_read.append(w)
        strict.append(w.strict);joined.append(w.joined);counts.update(w.breaks);ps+=w.paragraphs
    need(ps>0 and sum(map(sum,strict))>0,"no_admitted_body_paragraphs")
    def totals(groups):
        by=[sum(x//768 for x in widths) for widths in groups]
        return [sum(by),sum(n>0 for n in by),max((x for widths in groups for x in widths),default=0)]
    return units_read,dict(units=len(units),paragraphs=ps,letters=sum(map(sum,strict)),strict=totals(strict),
                joined=totals(joined),barriers=[counts[r] for r in REASONS])

