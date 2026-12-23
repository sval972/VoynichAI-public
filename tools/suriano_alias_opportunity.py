"""Answer-side opportunity counts only. No group key, letter values, names of lexical types or passages emitted."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,json,re,zipfile
import xml.etree.ElementTree as ET
from tools.suriano_referral_intake import CACHE,NS

def run():
    ledger=json.loads(Path("results/exploratory/20261202_suriano_addresses.json").read_bytes())
    groups=[g for g in ledger["groups"] if g["volume"]==5]
    # Leave out entire filze 2–4 that supplied the demonstrations. Take the next source volume only.
    # All dated partner starts must lie on leaf numbers unused by other selected dispatches.
    chosen=[]; occupied=set()
    for group in groups:
        leaves={face[:-1] for _,a,b in group["notes"] for face in (a,b)}
        if occupied.isdisjoint(leaves):
            chosen.append(group); occupied.update(leaves)
    ids={i:k for k,g in enumerate(chosen) for i,_,_ in g["notes"]}
    data=(CACHE/"05.docx").read_bytes()
    assert hashlib.sha256(data).hexdigest()==next(r["sha256"] for r in ledger["docx_receipts"] if r["source"].endswith("/05.docx"))
    from io import BytesIO
    doc=ET.fromstring(zipfile.ZipFile(BytesIO(data)).read("word/document.xml"))
    passages={}; refs=Counter()
    for para in doc.iter(NS+"p"):
        runs=list(para.iter(NS+"r"))
        def italic(r):
            el=r.find(NS+"rPr/"+NS+"i")
            return el is not None and el.get(NS+"val") not in ("false","0","off")
        def value(r):
            return "".join(t.text or "" for t in r.iter(NS+"t"))
        for q,r in enumerate(runs):
            ref=r.find(NS+"footnoteReference")
            if ref is None or (i:=ref.get(NS+"id")) not in ids:continue
            # The edition places the reference after the first word. Retain only an adjacent
            # explicit italic word and immediately following italic run, stopping at plain text/notes.
            refs[i]+=1
            if q==0 or not italic(runs[q-1]) or q+1>=len(runs) or not italic(runs[q+1]):continue
            left=value(runs[q-1])
            if not re.fullmatch(r"\s*[^\W\d_]+\s*",left):continue
            chars=[left]
            for nxt in runs[q+1:]:
                if not italic(nxt) or nxt.find(NS+"footnoteReference") is not None:break
                chars.append(value(nxt))
            tokens=re.findall(r"[^\W\d_]+","".join(chars).casefold())
            if tokens:passages[i]=tokens
    assert set(refs)==set(ids) and max(refs.values())==1
    by=defaultdict(Counter)
    for i,seq in passages.items():by[ids[i]].update(seq)
    total=sum(by.values(),Counter())
    support=Counter(w for c in by.values() for w in c)
    frequent={w for w,n in support.items() if n>=3 and len(w)>=2}
    foils={w:len([v for v in frequent if v!=w and abs(len(w)-len(v))<=1 and max(total[w],total[v])<=2*min(total[w],total[v])]) for w in frequent}
    return dict(volume=5,all_dispatches=len(groups),all_notes=sum(len(g["notes"]) for g in groups),
        disjoint_dispatches=len(chosen),notes=len(ids),distinct_start_leaf_numbers=len(occupied),
        distinct_page_pairs=len({(a,b) for g in chosen for _,a,b in g["notes"]}),
        italic_passage_heads=len(passages),dispatches_with_text=len(by),clear_tokens=sum(total.values()),
        types=len(total),frequent_across_three_dispatches=len(frequent),
        clear_types_with_two_length_frequency_decoys=sum(n>=2 for n in foils.values()),
        independently_keyed_fresh_cipher_aliases=0,confirmed_group_level_foils=0,
        disjoint_headings=[dict(heading=g["heading"],notes=g["notes"]) for g in chosen])
if __name__=="__main__":
    answer=run()
    Path("results/exploratory/20261202_suriano_alias_opportunities.json").write_text(json.dumps(answer,indent=2)+"\n")
    print({k:v for k,v in answer.items() if k!="disjoint_headings"})
