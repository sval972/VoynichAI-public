"""A matched passage counts once even if dozens of pairs of copies contain it."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json

from tools.carryover_calibration import Association,OUT,units
from tools.psautier_final_role import ID,INPUT,clean_xml,extract,signature


def diplomatic(e):
    if e.tag=="choice":
        ab=e.find("abbr")
        return diplomatic(ab) if ab is not None else "?"
    return (e.text or "").strip()+"".join(diplomatic(c)+(c.tail or "").strip() for c in e)


def prepare(doc):
    verses=extract(doc)
    wordinfo={}
    for col in doc.iter("zone"):
        if col.get("type")!="column":continue
        lines=[z for z in col if z.get("type")=="line"]
        for i,line in enumerate(lines):
            refs=[z.get(ID) for z in line if z.get("type")=="word"]
            for j,ref in enumerate(refs):
                assert ref not in wordinfo
                wordinfo[ref]=(col.get(ID),i,j,refs[0],refs[-1])
    byref={r["ref"]:r for rows in verses.values() for r in rows if r["ref"]}
    for w in doc.find(".//body").iter("w"):
        r=byref.get(w.get("facs","").lstrip("#"))
        if r is None:continue
        s=diplomatic(w).casefold()
        if r["role"] and r["changed"] is not None and s and not any(c.isspace() or c=="?" for c in s):
            r["words"]=(units(s),units(r["value"]))
            r["pos"]=wordinfo.get(r["ref"])
    return verses


def measure():
    assert sha256(INPUT.read_bytes()).hexdigest()=="dcbcf33bded31d30efbd5b15b6c898e9f6f999ccbbc9007f059eb0c31e7d1e64"
    fitted=[[],[]]
    pool=defaultdict(lambda:defaultdict(list))
    docs=[prepare(d) for d in clean_xml(INPUT).iter("TEI") if d.find(".//body") is not None]
    for d,vs in enumerate(docs):
        for v,rows in vs.items():
            sig=signature(rows)
            lookup={r["ref"]:r for r in rows}
            for k,(a,b) in enumerate(zip(rows,rows[1:])):
                if not a.get("pos") or not b.get("pos"):continue
                c1,i,j,first,last=a["pos"]
                c2,h,l,first2,last2=b["pos"]
                if c1!=c2:continue
                same=i==h and l==j+1
                across=h==i+1 and a["ref"]==last and b["ref"]==first2
                if v%2:
                    if same:
                        for z in range(2):fitted[z].append([a["words"][z],b["words"][z]])
                    continue
                if not (same or across):continue
                reverse=(lookup.get(last2,{}),lookup.get(first,{}))
                rev=tuple(r["words"] for r in reverse) if all(r.get("pos") for r in reverse) else None
                pool[v,k]["same" if same else "cross"].append((d,sig,a["words"],b["words"],rev,a["ref"],b["ref"]))
    models=[Association(x) for x in fitted]
    data=[]
    for (v,k),roles in sorted(pool.items()):
        pick=next(((a,b) for a,b in product(roles["cross"],roles["same"]) if a[0]!=b[0] and a[1]==b[1]),None)
        if pick is None:continue
        a,b=pick
        r=dict(verse=v,ordinal=k+1,copies=[a[0],b[0]],refs=[a[5:],b[5:]],
               diplomatic_edges_differ=(a[2][0][-1],a[3][0][0])!=(b[2][0][-1],b[3][0][0]),
               cross_edge_abbreviated=(a[2][0][-1],a[3][0][0])!=(a[2][1][-1],a[3][1][0]),
               same_edge_abbreviated=(b[2][0][-1],b[3][0][0])!=(b[2][1][-1],b[3][1][0]))
        for z,label in enumerate(("dipl","expanded")):
            m=models[z]
            f=m.score(a[2][z],a[3][z])
            r[label]=dict(forward=f,same_line=m.score(b[2][z],b[3][z]),
                          delta=f-m.score(a[4][0][z],a[4][1][z]) if a[4] else None)
        assert r["expanded"]["forward"]==r["expanded"]["same_line"]
        # Change rendition only and keep the learned scoring function fixed.
        r["expanded_under_dipl_score"]=models[0].score(a[2][1],a[3][1])
        data.append(r)
    return dict(witnesses=len(docs),train_pairs=[len(x) for x in fitted],loci=len(data),
                verses=sorted({r["verse"] for r in data}),copies=sorted({d for r in data for d in r["copies"]}),
                results=data)


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"psalter.json").write_text(json.dumps(measure(),indent=2)+"\n",encoding="utf8")
