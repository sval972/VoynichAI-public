"""Width-only authorized entry point. The shared stream parser has no file access."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unicodedata
from xml.etree import ElementTree as ET

PIN = "05dcb1b88a1be9ed81806babf96301cae06a601d855f52adfbf2e55a16bd1786"
SOURCE = Path("literature/raw/ENTRY_AND_COLUMN_20261201/vitruvius.xml")
OUT = Path("results/preparation/vitruvius_technical_width")
LANG = "{http://www.w3.org/XML/1998/namespace}lang"
WRAPPERS = {"div","div1","div2","div3","div4","body","text"}
INLINE = {"seg","hi","name","persName","placeName","rs","num","w","emph"}
LAYOUT = {"lb","pb","cb","milestone"}
PAIRS = {"[":"]","{":"}","⟨":"⟩","«":"»","“":"”","„":"“",'"':'"',"†":"†"}
TRANSPARENT_ATTRS = {"n","type","subtype",LANG,"lang","rend","key","ref","unit","ed",
                     "{http://www.w3.org/XML/1998/namespace}id"}


def tag(e):
    return e.tag.rsplit("}",1)[-1]


def excluded(e):
    lang = e.get(LANG,e.get("lang","la")).lower()
    return (lang not in {"la","lat","latin"} or "cert" in e.attrib or
            e.get("type","").lower() in {"supplied","unclear","editorial","conjecture","quotation","foreign"})


def normalize(s):
    return re.sub("[^a-z]","",unicodedata.normalize("NFKD",s.lower().replace("œ","oe").replace("æ","ae")))


def segments(root):
    """Yield book, paragraph, run, adjacent-to-previous, normalized text. Internal only."""
    body = root.find(".//{*}body")
    books = [e for e in body.iter() if tag(e) in WRAPPERS and e.get("subtype")=="book"]
    numbers = [int(e.get("n")) for e in books]
    if not numbers or numbers != sorted(set(numbers)):
        raise ValueError("invalid book inventory")
    parents={child:e for e in root.iter() for child in e}
    for book,number in zip(books,numbers,strict=True):
        parent=book
        language=None
        while parent is not None:
            if language is None:
                language=parent.get(LANG,parent.get("lang"))
            if "cert" in parent.attrib:
                raise ValueError("unsupported enclosing editorial state")
            parent=parents.get(parent)
        if (language or "la").lower() not in {"la","lat","latin"}:
            raise ValueError("unsupported enclosing language")
        paragraphs = {e:i for i,e in enumerate((e for e in book.iter() if tag(e)=="p"),1)}
        adjacent = False
        stack = []

        def rows(e):
            nonlocal adjacent
            if excluded(e):
                adjacent = False
                return
            if tag(e) in WRAPPERS:
                if (e.text or "").strip():
                    adjacent = False
                for c in e:
                    yield from rows(c)
                    if (c.tail or "").strip():
                        adjacent = False
                return
            if tag(e)!="p":
                if tag(e) not in LAYOUT or (e.text or "").strip() or len(e):
                    adjacent=False
                return

            def tokens(n):
                def text(s):
                    for ch in s or "":
                        if stack and ch==stack[-1]:
                            stack.pop()
                            yield None
                        elif ch in PAIRS:
                            stack.append(PAIRS[ch])
                            yield None
                        elif stack or ch in {"»","”","]","}","⟩"}:
                            yield None
                        elif ch.isalpha() and "LATIN" not in unicodedata.name(ch,""):
                            yield None
                        else:
                            yield ch
                yield from text(n.text)
                for child in n:
                    if not excluded(child) and tag(child) in INLINE and set(child.attrib)<=TRANSPARENT_ATTRS:
                        yield from tokens(child)
                    elif tag(child) in LAYOUT and not excluded(child) and not len(child) and not (child.text or "").strip():
                        pass
                    else:
                        yield None
                    yield from text(child.tail)

            buf = []
            run = 0
            for x in tokens(e):
                if x is not None:
                    buf.append(x)
                    continue
                s=normalize("".join(buf))
                if s:
                    run+=1
                    yield number,paragraphs[e],run,adjacent,s
                buf.clear()
                adjacent=False
            s=normalize("".join(buf))
            if s:
                yield number,paragraphs[e],run+1,adjacent,s
                adjacent=True
        yield from rows(book)


def widths(root):
    return [dict(book=b,paragraph=p,segment=i,letters=len(s),continues_previous=a,
                 eligible=True,reserved=False) for b,p,i,a,s in segments(root)]


def select(records):
    first={}
    for r in records:
        if r["eligible"] and not r["reserved"] and r["letters"]>=768:
            first.setdefault(r["book"],[r["book"],r["paragraph"],r["segment"],0,768])
    return list(first.values())[:4]


def fixture():
    sample = """<root><body><div subtype="book" n="1"><p>JÆk<note>aaa</note>wœ<foreign>abc</foreign>b</p>
    <p>cd<gap/>ef<q>gh</q>ij<add>kl</add>mn<del>op</del>qr<supplied>st</supplied>uv</p>
    <p>xy<unclear>z</unclear>a<hi>ß</hi>bγcd [xxx] xyz</p><head>cut</head><p>new</p>
    </div><div subtype="book" n="2"><p>next</p></div></body></root>"""
    actual=list(segments(ET.fromstring(sample)))
    assert [r[-1] for r in actual]==["jaek","woe","b","cd","ef","ij","mn","qr","uv","xy","ab","cd","xyz","new","next"]
    assert [r[-2] for r in actual]==[False,False,False,True,False,False,False,False,False,True,False,False,False,False,False]
    assert all(set(r)=={"book","paragraph","segment","letters","continues_previous","eligible","reserved"} for r in widths(ET.fromstring(sample)))
    s="<r><body>"+"".join(f"<div subtype='book' n='{i}'><p>"+("a"*767)+"<note/>bb</p><p>"+("b"*768)+"</p></div>" for i in range(1,6))+"</body></r>"
    assert select(widths(ET.fromstring(s)))==[[i,2,1,0,768] for i in range(1,5)]
    print("Widths, normalized letters, every editorial tail, paragraph edges and selection passed")


def main():
    if sys.argv[1:]==["fixture"]:
        fixture()
        return
    if sys.argv[1:]!=["project"] or not __debug__:
        raise ValueError("expected fixture or project; assertions required")
    OUT.mkdir(exist_ok=False)
    raw=SOURCE.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError("edition mismatch")
    rec=widths(ET.fromstring(raw))
    if sorted({r["book"] for r in rec})!=list(range(1,11)):
        raise ValueError("incomplete book inventory")
    result=dict(source=PIN,rows=rec,selected=select(rec))
    with (OUT/"widths.json").open("x",encoding="ascii") as f:
        json.dump(result,f,separators=(",",":"))
    print("Numeric projection sealed",len(rec),"runs;",len(result["selected"]),"qualifying selections")


if __name__=="__main__":
    main()
