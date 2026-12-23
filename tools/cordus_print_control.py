"""Public print-only development reader. No Borg file or key."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import unicodedata
import xml.etree.ElementTree as ET

CACHE=Path('tmp/cordus_fontana')
PLINY=Path('literature/raw/MARGIN_COLUMN/workshop_pliny_norm.txt')
OUT=Path('results/feasibility/cordus_recipe_calibration.json')
# Inclusive zero-based hOCR lines on a physical scan. Running titles, catchwords
# and commentary blocks are omitted. Preserve separate lines, including short ones.
BLOCKS=[
 [(212,4,30),(213,3,12)],[(213,14,35),(213,39,45)],
 [(214,3,34)],[(214,36,42),(215,2,3)],[(215,5,19),(215,27,29)],
 [(215,31,32),(216,2,27),(216,30,35)]]
# First line of each body, separately checked against the print for the 15 letters
# required. Titles, dosage numerals and spelling elsewhere are not answer data.
FIRST=['Cannas seu siliquas','Prunorum Damascenorum','Prunorum numero xii',
       'Confectionis Cassiae extractae','Violarum id est florum','Passularum enucleatarum']

def norm(s):
    s=re.sub(r'^\s*R[.,]\s*','',s)
    s=s.lower().replace('ſ','s').replace('ß','ss').replace('æ','ae').replace('œ','oe')
    s=s.replace('j','i').replace('v','u')
    return ''.join(c for c in unicodedata.normalize('NFKD',s) if 'a'<=c<='z')

def pattern(s):
    d={}
    return tuple(d.setdefault(t,len(d)) for t in s)

def predict(prefix,offer):
    hits=[]
    for rid,lines in offer.items():
        for row,s in enumerate(lines):
            for pos in range(len(s)-len(prefix)+1):
                p=s[pos:pos+len(prefix)]
                if pattern(p)==pattern(prefix):
                    hits.append((rid,row,pos,s[pos+len(p):pos+len(p)+3],dict(zip(p,prefix))))
    if not hits: return dict(status='no match')
    if len({r[0] for r in hits})!=1: return dict(status='recipe tie',offsets=len(hits))
    nexts={h[3] for h in hits}
    if len(nexts)!=1 or len(next(iter(nexts)))!=3: return dict(status='missing or conflicting continuation',offsets=len(hits))
    if any(any(c not in m for c in tail) for _,_,_,tail,m in hits):
        return dict(status='uncovered letter',offsets=len(hits))
    opaque={tuple(m[c] for c in tail) for _,_,_,tail,m in hits}
    if len(opaque)!=1: return dict(status='conflicting mappings',offsets=len(hits))
    return dict(status='forecast',recipe=hits[0][0],letters=next(iter(nexts)),
                opaque=next(iter(opaque)),offsets=len(hits))

def main():
    pages={}
    files=[CACHE/'bsb.json',PLINY]
    for no in range(212,217):
        path=CACHE/f'page{no}.html'
        pages[no]=[''.join(n.itertext()).strip() for n in ET.parse(path).iter() if n.get('class')=='ocr_line']
        files.extend([path,CACHE/f'print{no}.jpg'])
    recipes=[[norm(s) for p,a,b in block for s in pages[p][a:b+1]] for block in BLOCKS]
    candidates={i:lines for i,lines in enumerate(recipes)}
    assert all(len(norm(s))>=15 for s in FIRST)
    pliny=norm(PLINY.read_text('utf8'))
    records=[]
    private=[]
    # Recipe numbers are opaque to inference and the offer order is scrambled.
    rng=Random(194910)
    ids=rng.sample(range(1000,10000),6)
    for i,lines in candidates.items():
        near=sorted((j for j in candidates if j!=i),key=lambda j:(abs(i-j),j))
        common='secundumartem'
        # Formula queries are confined to a line. Absence or insufficient continuation
        # remains in the denominator. Formula is graded on OCR, separately from ink.
        formula=next((s[s.index(common):] for s in lines[1:] if common in s),'')
        for arm,truth,s,offer in [
            ('body/present',i,norm(FIRST[i]),[i,near[0]]),
            ('body/absent',None,norm(FIRST[i]),near[:2]),
            ('formula/present',i,formula,[i,near[0]]),
            ('formula/absent',None,formula,near[:2]),
            ('Pliny/absent',None,pliny[(i+1)*1000:(i+1)*1000+15],[i,(i+1)%6])]:
            rng.shuffle(offer)
            mapping=dict(zip('abcdefghijklmnopqrstuvwxyz',rng.sample(range(10000,20000),26)))
            if len(s)<15:
                pred={'status':'short or absent line'}
            else:
                pred=predict(tuple(mapping[c] for c in s[:12]),{ids[j]:candidates[j] for j in offer})
            serial=str(len(records))
            records.append(dict(serial=serial,**pred))
            private.append((arm,i,truth,s[12:15],tuple(mapping[c] for c in s[12:15])))
    lock=json.dumps(records,sort_keys=True).encode()
    (CACHE/'cordus_forecasts.json').write_bytes(lock)
    replay=json.loads((CACHE/'cordus_forecasts.json').read_bytes())
    graded=[]
    for r,(arm,i,truth,letters,opaque) in zip(replay,private,strict=True):
        if r['status']!='forecast': outcome='abstained'
        elif tuple(r['opaque'])!=opaque: outcome='rejected by continuation'
        elif truth is not None and r['recipe']==ids[truth] and r['letters']==letters: outcome='accepted correct'
        else: outcome='false acceptance'
        graded.append(dict(case=i+1,arm=arm,prefix_status=r['status'],outcome=outcome))
    out=dict(files={p.name:sha256(p.read_bytes()).hexdigest() for p in files},rows=graded,
             first_15_print_matches_ocr=[norm(FIRST[i])[:15]==r[0][:15] for i,r in enumerate(recipes)],
             recipe_line_counts=list(map(len,recipes)),forecast_sha256=sha256(lock).hexdigest())
    OUT.write_text(json.dumps(out,indent=1)+'\n','utf8')
    print(Counter((r['arm'],r['prefix_status'],r['outcome']) for r in graded))
    print(out['first_15_print_matches_ocr'])

if __name__=='__main__': main()
