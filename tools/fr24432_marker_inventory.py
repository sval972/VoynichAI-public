"""Check which written sign the edition actually supplies at marked boundaries."""
from collections import Counter
import json
from xml.etree import ElementTree as ET
from PIL import Image, ImageDraw
import fr24432_words as tei

def inventory():
    tree=ET.parse(tei.SOURCE)
    for e in tree.iter():
        e.tag=e.tag.rsplit("}",1)[-1]
    body=tree.find(".//body")
    raw=Counter((e.get("break","implicit"),e.get("rend","none")) for e in body.iter("lb"))
    projections={}
    for view,folio in ((597,"295r"),(629,"310r")):
        stem=f"btv1b52516597g_f{view}"
        im=Image.open(tei.SOURCE.parent/(stem+".jpg"))
        lines=ET.parse(tei.SOURCE.parent/(stem+".xml")).findall(".//{*}TextLine")
        strings=[l.find("{*}String").get("CONTENT","").strip() for l in lines]
        projections[folio]=(view,im,lines,strings)
    punctuation=tei.PUNCT
    try:
        tei.PUNCT="" # This source inventory needs every original punctuation character.
        units=tei.corpus(body)
    finally:
        tei.PUNCT=punctuation
    counts=Counter()
    endings={}
    examples=[]
    for work,genre,uid,ls,_ in units:
        for a,b in zip(ls,ls[1:]):
            if a.bad or b.bad or not a.tokens or not b.tokens:
                continue
            k=(b.before,b.rend or "none")
            last=a.tokens[-1][0][-1:]
            counts[k]+=1
            endings.setdefault(k,Counter())[last]+=1
            if a.folio not in projections:continue
            view,im,lines,strings=projections[a.folio]
            words=[v for v,_ in a.tokens]
            hits=[j for j,s in enumerate(strings) if s.split()[:1]==words[:1] and
                  s.split()[-1:]==words[-1:]]
            if len(hits)==1:
                j=hits[0]
                examples.append(dict(view=view,index=j,break_key=b.before,rend=b.rend,unit=uid,
                                     written_tail=words[-1],alto_tail=strings[j].split()[-1]))
    # First two linked examples in each category per available photograph.
    chosen=[]
    seen=Counter()
    for r in examples:
        cat=r["view"],r["rend"],r["break_key"]
        if seen[cat]<2:
            chosen.append(r)
        seen[cat]+=1
    montage=Image.new("RGB",(370,120*len(chosen)),"white")
    draw=ImageDraw.Draw(montage)
    for i,r in enumerate(chosen):
        view,im,lines,_=next(p for p in projections.values() if p[0]==r["view"])
        l=lines[r["index"]]
        x,y,w,h=(int(l.get(k)) for k in ("HPOS","VPOS","WIDTH","HEIGHT"))
        region=im.crop((x+w-205,y-8,x+w+100,y+h+10))
        region.thumbnail((285,115))
        montage.paste(region,(65,i*120))
        draw.text((2,i*120+20),f"{view}/{r['index']+1}",fill="black")
    montage.save("tmp/fr_division_ends.jpg")
    return dict(raw={" ".join(k):v for k,v in raw.items()},written={
        " ".join(k):dict(n=n,ends=endings[k]) for k,n in counts.items()},
        aligned_examples=chosen,raw_ascii_hyphens=sum(t.count("-") for t in body.itertext()))

if __name__=="__main__":
    data=inventory()
    (tei.OUT/"marker_inventory.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print([(x['view'],x['index']+1,x['rend'],x['break_key']) for x in data['aligned_examples']])
