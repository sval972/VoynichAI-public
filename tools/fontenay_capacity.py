"""Admission only: keep the two onset locations unordered with respect to the outcome."""
from itertools import combinations
from collections import Counter
import json
from statistics import median
from fontenay_opportunities import SRC,OUT,ID,admission,clean_xml

def screen(t,source):
    z=clean_xml(next(SRC.glob("*"+source+"-zones.xml")))
    links=clean_xml(next(SRC.glob("*"+source+"-links.xml")))
    zones={e.get(ID):e for e in z.iter("zone")}
    by_word={}
    status=Counter()
    for link in links.find(".//linkGrp[@type='words']"):
        token,ref=link.get("target").split()
        zone=zones[ref.removeprefix("img:")]
        word=token.removeprefix("txt:")
        assert zone.get("type")=="word"
        status[(word.split("_")[0],zone.get("ana"))]+=1
        if zone.get("ana")=="ori:valid-y" and word.startswith("w_"):
            by_word[word]=tuple(int(zone.get(a)) for a in ("ulx","lrx","uly","lry"))
    hs=[int(e.get("uly")) for e in z.iter("zone") if e.get("type")=="line"]
    pitch=median([b-a for a,b in zip(hs,hs[1:]) if b>a])
    options=[]
    for rows in admission(t,return_words=True).values():
        for a,b in combinations(rows,2):
            if a[3]==b[3] or a[0]==b[0] or a[1]!=b[1] or a[1]=="initial":
                continue
            if a[1]!="final" and abs(a[0]-b[0])>2:
                continue
            if a[2] not in by_word or b[2] not in by_word:
                continue
            donors=[by_word[c[2]] for c in rows if c[0] not in (a[0],b[0]) and not c[3] and c[2] in by_word]
            if not donors:continue
            width=max(e[1]-e[0] for e in donors)
            ordered=sorted((a,b),key=lambda c:c[0])
            onsets=[by_word[c[2]][0] for c in ordered]
            options.append(dict(role=a[1],remaining=[c[5] for c in ordered],
               lines=[c[0] for c in ordered],onsets=onsets,
               ys=[(by_word[c[2]][2]+by_word[c[2]][3])//2 for c in ordered],
               full_width_upper_observed=width,reference_occurrences=len(donors),
               tight_possible_if_edge_at_most=max(onsets)+width,
               absolute_onset_difference=abs(onsets[0]-onsets[1])))
    return dict(pitch=pitch,validations={str(k):v for k,v in status.items()},opportunities=options)

if __name__=="__main__":
    result={}
    for t in clean_xml(SRC/"Fontenay-w.xml").iter("TEI"):
        pb=t.find(".//body//pb")
        if pb is None:continue
        stem=pb.get("facs").split(".")[0]
        if list(SRC.glob("*"+stem+"-zones.xml")):
            result[stem]=screen(t,stem)
    (OUT/"capacity.json").write_text(json.dumps(result,indent=2)+"\n")
    for s,r in result.items():
        pits=[x for x in r["opportunities"] if x["remaining"] in ([1,1],[0,0])]
        print(s,r["pitch"],max((x["tight_possible_if_edge_at_most"] for x in r["opportunities"]),default=0),
              [(x["lines"],x["ys"],x["onsets"],x["full_width_upper_observed"]) for x in pits])
