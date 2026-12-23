"""Held-sheet historical controls for prediction from the two flanking indicators."""
from collections import Counter,defaultdict
from math import log
import json, random, re
from tools.indicator_state_layout import OUT
from tools.margin_disk_feasibility import latin,OUTER
from tools.herbal_control_opportunity import ET,NS,file_checked,flattened,paragraph

TAGS="pfkt"

def rubric_words():
    root=ET.fromstring(file_checked("gerard_A01622.xml","cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2"))
    result=defaultdict(list)
    for section in root.iterfind(".//"+NS+"div[@type='characteristic']"):
        title=" ".join(re.findall("[a-z]+",flattened(section.find(NS+"head")).lower())).removeprefix("the ")
        if title in ("description","place","time","names"):
            result[title].extend(re.findall("[a-z]+"," ".join(paragraph(p) for p in section.findall(NS+"p")).lower()))
    return dict(zip(TAGS,[result[k] for k in ("description","place","time","names")],strict=True))

def compare(frame,streams):
    allby=defaultdict(Counter);local=defaultdict(Counter)
    for row,stream in zip(frame,streams,strict=True):
        sheet,tag=row[0],row[6]
        allby[tag].update(stream);local[sheet,tag].update(stream)
    per=defaultdict(list)
    for row,stream in zip(frame,streams,strict=True):
        sheet,prior,later=row[0],row[6],row[7]
        scores=[]
        for tag in (prior,later):
            ref=allby[tag]-local[sheet,tag]
            scores.append(sum(log((ref[s]+1)/(ref.total()+26)) for s in stream)/len(stream))
        per[sheet].append(scores[0]-scores[1])
    means=[sum(v)/len(v) for v in per.values()]
    return dict(positive_sheets=sum(d>0 for d in means),sheets=len(means),
                advantage=sum(means)/len(means),qualifies=sum(means)/len(means)>.05 and sum(d>0 for d in means)>=.7*len(means))

def run():
    frame=json.loads((OUT/"indicator_layout.json").read_bytes())["panels"]["common"]["rows"]
    topics=rubric_words()
    results=[]
    for book in ("GEN","EXO","LEV"):
        words=latin(book)
        for case in range(12):
            rng=random.Random(301502+case)
            shifts=dict(zip(TAGS,rng.sample(range(24),4),strict=True))
            pages=sorted({r[2] for r in frame})
            page_key={p:rng.randrange(24) for p in pages}
            # Permute identities on each page, consistently at every physical marker.
            perm={p:dict(zip(TAGS,rng.sample(TAGS,4),strict=True)) for p in pages}
            banks={k:words[5000+case*60+i*10:5000+case*60+i*10+4] for i,k in enumerate(TAGS)}
            offsets={k:(case*200) for k in TAGS}
            seq=defaultdict(list);start=case*127
            for row in frame:
                sheet,_,page,_,_,_,a,b,n=row
                text=words[start:start+n];start+=n
                assert len(text)==n
                indices=[OUTER.index(c) for c in "".join(text)]
                def add(name,shift):seq[name].append([(x+shift)%24 for x in indices])
                add("switch",shifts[a]);add("misplaced",shifts[perm[page][a]])
                add("no_switch",0);add("page",page_key[page])
                phrase=banks[a]
                seq["phrase"].append("".join(phrase[i%len(phrase)] for i in range(n)))
                t=offsets[a];chunk=topics[a][t:t+n];assert len(chunk)==n
                seq["rubric"].append("".join(chunk));offsets[a]+=n
            assert start==(case+1)*127
            results.append(dict(book=book,case=case,by_mode={k:compare(frame,v) for k,v in seq.items()}))
    (OUT/"state_controls.json").write_text(json.dumps(results,indent=1)+"\n")
    for b in ("GEN","EXO","LEV"):
        print(b,{k:sum(r["by_mode"][k]["qualifies"] for r in results if r["book"]==b) for k in results[0]["by_mode"]})
if __name__=="__main__":run()

