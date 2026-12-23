"""Count paragraph opportunities from line boxes and paint, with all sign fields suppressed."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median
import csv,io,json,re
from zipfile import ZipFile
import cv2
import numpy as np
from tools.allen_page_snapshot import pages
from tools.conjugate_evaluation_inventory import SPANS
from tools.marked_entry_layout import SIDES,marked
from tools.sheet_coverage_frame import connection

OUT=Path("results/preparation/gallows_layout_only")
CONTACT={"f105r","f105v","f106r","f108v","f111r"}
def median_or(items,default):
    return median(items) if items else default

def boxes(page):
    result=defaultdict(list)
    with ZipFile(Path("tmp/allen_20261130")/(page+".zip")) as z:
        for r in csv.DictReader(io.StringIO(z.read(page+"/words.tsv").decode()),delimiter="\t"):
            if all(r[k] for k in ("box_x0","box_x1","box_y1")):
                result[r["locus"]].append(tuple(int(r[k]) for k in ("word","box_x0","box_x1","box_y1")))
        ids={}
        for r in csv.DictReader(io.StringIO(z.read(page+"/words.tsv").decode()),delimiter="\t"):
            ids[r["word_id"]]=(r["locus"],int(r["word"]))
        slots=Counter()
        for r in csv.DictReader(io.StringIO(z.read(page+"/letters.tsv").decode()),delimiter="\t"):
            slots[ids[r["word_id"]]]+=1
    size=defaultdict(lambda:[0,0])
    for (l,i),v in slots.items():
        size[l][0]+=v
        size[l][1]+=v if i!=1 else 0
    return result,size

def paint(page):
    if page in SIDES:
        return marked(page)
    if page not in CONTACT:
        return []
    # The other five pre-existing contact photographs start at x80,y120.
    im=cv2.imread(str(Path("data/images/known_offset_opportunity")/(page+".jpg")))[:,:800].astype("int16")
    flag=((im[:,:,2]>1.65*im[:,:,1]) & (im[:,:,2]>1.5*im[:,:,0])).astype("uint8")
    _,_,stats,centers=cv2.connectedComponentsWithStats(cv2.morphologyEx(flag,cv2.MORPH_CLOSE,np.ones((3,3),"uint8")))
    return [(80+round(x),120+round(y)) for (x,y),(_,_,w,h,a) in zip(centers[1:],stats[1:])
            if 7<=w<=95 and 7<=h<=95 and a>=45]

def geometry(db,page,g,part,section):
    records,size=boxes(page)
    nleaf=int(re.match(r"f(\d+)",page)[1])
    q,(lo,hi)=next((q,v) for q,v in SPANS.items() if v[0]<=nleaf<=v[1])
    sheet=(q,min(nleaf,lo+hi-nleaf))
    # Identity-free per-line sizes for generated panels. The first word is excluded on line 1.
    data=db.execute("""SELECT locus_id, source_id, locus_type,json_extract(record_json,'$.locus_number'),
              json_array_length(record_json,'$.strict_tokens'),
              (SELECT sum(length(value)) FROM json_each(record_json,'$.strict_tokens')),
              length(json_extract(record_json,'$.strict_tokens[0]'))
              FROM loci WHERE page=? AND folio_group=? AND split=? AND source_id IN ('IT','ZL')""",
              (page,g,part)).fetchall()
    rows=defaultdict(dict)
    for l,w,role,n,words,letters,first in data:
        rows[l][w]=(role,n,words,letters,first)
    line={}
    for l,rs in rows.items():
        if set(rs)!={"IT","ZL"} or rs["ZL"][:2]!=rs["IT"][:2] or rs["ZL"][0] not in ("P0","P1"):
            continue
        w=sorted(records.get(l,[]))
        if len(w)<3 or w[0][0]!=1:continue
        tail=w[1:]
        slopes=[(v[3]-u[3])/(v[1]-u[1]) for u,v in combinations(tail,2) if v[1]-u[1]>=80]
        slope=median_or(slopes,0)
        y=median(r[3]-slope*(r[1]-w[0][1]) for r in tail)
        sizes=[(r[3] or 0,r[4] or 0) for r in rs.values()]
        n=int(rs["ZL"][1])
        line[n]=dict(map_whole=size[l][0],map_inner=size[l][1],x=w[0][1],end=max(r[2] for r in w),y=y,slope=slope,
                     interior=min(max(0,a-b) for a,b in sizes),whole=min(a for a,b in sizes))
    gaps={i:line[i]["y"]-(line[i-1]["y"]+line[i-1]["slope"]*(line[i]["x"]-line[i-1]["x"]))
          for i in line if i-1 in line}
    pitch=median_or([v for v in gaps.values() if v>0],0)
    dst=dict(section=section,sheet=sheet,ordinary_boxed=len(line),windows=[],unresolved_paint=0,adjacent_pitch=pitch)
    if pitch<=0:return dst
    reds=Counter()
    if section=="S":
        for x,y in paint(page):
            opts=sorted((abs(line[i]["y"]+line[i]["slope"]*(x-line[i]["x"])-.18*pitch-y),i)
                        for i in line if 8<=line[i]["x"]-x<=270)
            if opts and opts[0][0]<=28 and (len(opts)==1 or opts[1][0]-opts[0][0]>=12):
                reds[opts[0][1]]+=1
            else:dst["unresolved_paint"]+=1
    clear=set(i for i,v in gaps.items() if v>=1.8*pitch)
    questionable=set(i for i,v in gaps.items() if not .55*pitch<=v<=1.45*pitch)
    starts=clear|set(reds)|{1}
    dst.update(geometry_gaps=len(clear),paint_attached=sum(n==1 for n in reds.values()),
               paint_duplicate=sum(n>1 for n in reds.values()),gray_gaps=len(questionable-clear))
    for i,r in sorted(line.items()):
        role="top" if i==1 else "mid"
        evidence="red" if reds[i]==1 else "gap" if i in clear else "top" if i==1 else "ambiguous" if reds[i]>1 or i in questionable else "ordinary"
        if i not in starts and evidence=="ordinary" and i-1 not in line: evidence="ambiguous"
        span=all(j in line and j not in starts|questionable for j in (i+1,i+2))
        width=r["end"]-r["x"]
        # Neighboring occupied envelopes are a layout proxy, not available writing room.
        neighbor=[a["end"]-a["x"] for j,a in line.items() if abs(i-j) in (1,2,3)]
        env=median_or(neighbor,0)
        mass=[r["interior"],*(line.get(j,{}).get("whole",0) for j in (i+1,i+2))]
        j=i+2
        later=0
        later_lines=0
        while j in line and j not in starts|questionable:
            later+=line[j]["map_whole"]
            later_lines+=1
            j+=1
        map_mass=[r["map_inner"],line.get(i+1,{}).get("map_whole",0),later]
        dst["windows"].append(dict(map_mass=map_mass,later_lines=later_lines,line=i,evidence=evidence,role=role,three=span,proxy_width=round(env),
               short_footprint=bool(env and width<=.75*env),mass=mass,
               band=min(3,4*(i-1)//max(line)),red=reds[i],gap=i in clear))
    return dst

def main():
    allowed=pages()
    index=json.loads(Path("tmp/allen_20261130/index.json").read_bytes())
    panel={}
    with connection() as db:
        for r in index["pages"]:
            p=r["page"]
            if p in allowed and r["section"] in ("H","S"):
                panel[p]=geometry(db,p,*allowed[p],r["section"])
    # Disjoint same-page envelope/position sham triplets. Keep actual starts distinct.
    for d in panel.values():
        windows=d["windows"]
        active=[w for w in windows if w["evidence"] in ("red","gap","top") and w["three"]]
        sham=[w for w in windows if w["evidence"]=="ordinary" and w["three"]]
        used=set()
        for w in active:
            w["sham_proxy"]=None
            opts=[t for t in sham if t["band"]==w["band"] and abs(t["proxy_width"]-w["proxy_width"])<=.1*w["proxy_width"]
                  and all(abs(t["line"]-a["line"])>=3 for a in active)
                  and all(abs(t["line"]-j)>=3 for j in used)]
            if opts:
                t=min(opts,key=lambda t:(abs(t["line"]-w["line"]),t["line"]))
                w["sham_proxy"]=t["line"]
                used.add(t["line"])
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"geometry.json").write_text(json.dumps(panel,sort_keys=True,separators=(",",":"))+"\n")
    for arm in ("S","H"):
        ds=[d for d in panel.values() if d["section"]==arm]
        print(arm,len(ds),Counter((w["evidence"],w["three"]) for d in ds for w in d["windows"]))
        for e in ("red","gap","top"):
            rows=[(tuple(d["sheet"]),w) for d in ds for w in d["windows"] if w["evidence"]==e and w["three"]]
            print(e,len(rows),len(set(s for s,w in rows)),sum(w["sham_proxy"] is not None for s,w in rows),
                  sum(w["short_footprint"] for s,w in rows),sum(min(w["mass"])>0 for s,w in rows))
if __name__=="__main__":main()
