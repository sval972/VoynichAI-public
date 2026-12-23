"""Only checked external facsimiles and OSTA ordinal fields. No project target."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import re

ROOT=Path(__file__).resolve().parents[1]


def verify_images():
    src=ROOT/'results/preparation/20261203_degree_pictures/sources.json'
    sources=json.loads(src.read_bytes())['retrieved']
    for i in range(150,166):
        name=f'munich_{i}_750.jpg'
        row,=[r for r in sources if r['file']==name]
        path=ROOT/'downloads/degree_pictures_20261203'/name
        assert sha256(path.read_bytes()).hexdigest()==row['sha256']
        assert f'bsb00026866_{i:05}' in row['url']
    print('16 historical scan hashes verified. Visual readings reported separately.')


def ordinals():
    raw=(ROOT/'literature/raw/MARGIN_COLUMN/osta_lap.txt').read_bytes()
    assert sha256(raw).hexdigest()=='dbb273f451f89a811ae2a09cf08d8bea4bace7ee3a5399b2901342660feae0d5'
    text=raw.decode()
    starts=list(re.finditer(r'\{RUB\.',text))
    def lineno(i):return text.count('\n',0,starts[i].start())+1
    def field(i):
        lead=text[starts[i].end():starts[i+1].start()].split('{IN',1)[1]
        s=' '.join(re.sub(r'-\s*\n\s*','',lead).split())
        return re.search(r'(?i)\bde(?:l|\[l\])(?:os)?\.?\s+(.{1,25}?)\s+grados?\b',s[:90])[1]
    def value(s):
        if not re.fullmatch(r'[.xvij]+',s.replace('<<o>>','')):return None
        x=s.replace('<<o>>','').replace('.','').replace('j','i')
        digits=[dict(i=1,v=5,x=10)[c] for c in x]+[0]
        return sum(a if a>=b else -a for a,b in zip(digits,digits[1:]))
    forms=[]
    for start in (91,123,154,185,216):
        group=[field(i) for i in range(start,start+30)]
        forms.append(group)
        roman=[(k+1,value(s)) for k,s in enumerate(group) if value(s)!=None]
        print('rubric index, first and last line, Roman forms, divergences (index, value, line)',
              start,lineno(start),lineno(start+29),len(roman),
              [(k,v,lineno(start+k-1)) for k,v in roman if v!=k])
    print('identical field counts, pairs in combination order',
          [sum(x==y for x,y in zip(a,b)) for a,b in combinations(forms,2)])


if __name__=='__main__':
    verify_images()
    ordinals()
