"""Exposed period comparison. The estimator takes just a sequence of opaque IDs."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

OUT = Path('results/preparation/20261203_dee597')
SOURCE = Path('tmp/dee597')
SCHEDULES = [7,12,19,24,31,38,47,54]

def extract_sources():
    # Use the existing project reader, leaving copyrighted scans in the local cache.
    sys.path.insert(0,str(Path('envs/E1103_pdf').resolve()))
    import pymupdf
    receipts=json.loads((OUT/'sources.json').read_bytes())
    for name in ('paper','ambix'):
        file=SOURCE/(name+'.pdf')
        assert sha256(file.read_bytes()).hexdigest()==receipts[file.name]['sha256']
        with pymupdf.open(file) as pdf:
            for index in ((3,4) if name=='paper' else (10,11)):
                (SOURCE/f'{name}{index}.txt').write_text(pdf[index].get_text(),encoding='utf8')

def fundamental(rows):
    return next(p for p in range(1,len(rows)+1) if len(rows)%p==0 and all(x==rows[i%p] for i,x in enumerate(rows)))

def pairs(counts):
    return sum(n*(n-1)//2 for n in counts)

def detect(ids):
    n=len(ids)
    if n<8:
        return None, None, {}
    base=pairs(Counter(ids).values())/(n*(n-1)/2)
    if not 0<base<1:
        return None, None, {}
    scores={}
    for p in range(2,min(128,n//4)+1):
        q,r=divmod(n,p)
        available=(p-r)*q*(q-1)//2+r*q*(q+1)//2
        matches=sum(pairs(Counter(ids[j::p]).values()) for j in range(p))
        excess=matches/available-base
        scores[p]=(excess*math.sqrt(available/(base*(1-base))), excess, matches, available)
    top=min(scores,key=lambda p:(-scores[p][0],p))
    z,excess,_,_=scores[top]
    if z<5 or any(score[0]==z and top%p and p%top for p,score in scores.items()):
        return None,top,scores
    choice=min(p for p,s in scores.items() if top%p==0 and s[0]>=5 and s[1]>=.8*excess)
    return choice,top,scores

def opaque(seq,seed):
    rng=random.Random(seed)
    syms=sorted(set(seq))
    shuffled=list(range(len(syms)))
    rng.shuffle(shuffled)
    key=dict(zip(syms,shuffled))
    return [key[c] for c in seq]

def folded(text):
    return re.findall('[a-z]+',unicodedata.normalize('NFKD',text.lower()).encode('ascii','ignore').decode())

def body(node):
    if node.tag in ('del','comment','head'):
        return ''
    if node.tag=='lb':
        return '\n'
    return (node.text or '')+''.join(body(c)+(c.tail or '') for c in node)

def recipes():
    src=Path('literature/raw/ENTRY_AND_COLUMN_20261201/bnf_tc.xml')
    receipt=json.loads((src.parent/'receipt.json').read_bytes())[0]
    assert sha256(src.read_bytes()).hexdigest()==receipt['sha256']
    seen=set()
    for div in ET.parse(src).iter('div'):
        if div.get('categories') not in ('casting','painting','medicine','varnish','metal process'):
            continue
        leaf=re.match(r'p(\d+)',div.attrib['id'])[1]
        for el in div.findall('ab'):
            if leaf in seen or any(n.tag in ('gap','ill') for n in el.iter()):
                continue
            words=folded(body(el))
            if sum(map(len,words))>=1150:
                seen.add(leaf)
                yield div.attrib['id'],words

def models(words,panel,index):
    sequence=''.join(words)
    rng=random.Random(f'Dee-period-20261203:{panel}:{index}')
    rows=[rng.sample(range(26),26) for _ in range(12)]
    schedule=[rng.randrange(12) for _ in range(SCHEDULES[index])]
    true=fundamental([tuple(rows[r]) for r in schedule])
    cycled=[rows[schedule[i%len(schedule)]][ord(s)-97] for i,s in enumerate(sequence)]
    first={}
    copied=''.join(first.setdefault(len(w),w) for w in words)
    phrase=''.join(words[:6])
    template=(phrase*(len(sequence)//len(phrase)+1))[:len(sequence)]
    return true, dict(positive=cycled,mono=opaque(sequence,rng.random()),word_copy=opaque(copied,rng.random()),phrase=opaque(template,rng.random()))

def layout():
    # The journal PDF has a column-independent literal block on pp. 159–160.
    start=(SOURCE/'ambix10.txt').read_text('utf8').split('Hermeticae Philosophiae medulla.\n')[1].split('24 The cipher')[0]
    end=(SOURCE/'ambix11.txt').read_text('utf8').split('Latin plaintext')[0]
    sides=[s.strip().splitlines() for s in (start+end).split('[page break]')]
    assert list(map(len,sides))==[18,20]
    def parts(line):
        return [re.sub('[^a-z]','',part.lower()) for part in re.split(r'\[[^]]*\]',line)]
    samples={}
    for side,lines in zip(('13v','13r'),sides,strict=True):
        for i,line in enumerate(lines,1):
            for k,s in enumerate(parts(line),1):
                if s:
                    samples[f'line/{side}/{i}/{k}']=s
        for i,s in enumerate(parts(''.join(lines)),1):
            if s:
                samples[f'stretch/{side}/{i}']=s
        samples['adopted/'+side]=re.sub('[^a-z]','',''.join(lines).lower())
    samples['adopted/whole']=samples['adopted/13v']+samples['adopted/13r']
    return samples

def main():
    extract_sources()
    assert fundamental([('u','v'),('v','u')]*3)==2
    assert detect([0]*20)[:2]==(None,None)
    assert detect([0,1]*32)[0]==2
    spans=layout()
    # Fixed example from existing masks: offset 4..42 compound, 5..52 raw.
    frame=json.loads(Path('results/E2392/frame.json').read_bytes())['lines']
    eligible=[(k,r) for k,r in sorted(frame.items()) if r['reason']=='original enrollment' and
         r.get('union_slots')==r.get('rank_agreements') and
         all(isinstance(r.get(t),dict) and r[t]['IT']==r[t]['ZL'] and len(r[t]['IT'])>=4 for t in ('raw','compound'))]
    addr,row=eligible[0]
    lengths={t:row[t]['IT'][-1]-row[t]['IT'][0] for t in ('raw','compound')}
    sizes=sorted(set(map(len,spans.values()))|set(lengths.values()))
    selected=list(recipes())[:16]
    assert len(selected)==16
    controls={}
    for i,(entry,words) in enumerate(selected):
        panel='development' if i<8 else 'challenge'
        true,arms=models(words,panel,i%8)
        assert max(sizes)<=min(map(len,arms.values()))
        controls[entry]=dict(panel=panel,true_period=true,
            by_length={n:{name:detect(ids[:n])[:2] for name,ids in arms.items()} for n in sizes})
    # Save all out-of-source forecasts before applying to the exposed manuscript.
    write('controls',controls)
    results={}
    for label,s in spans.items():
        call,top,scores=detect(opaque(s,'blinded:'+label))
        results[label]=dict(length=len(s),call=call,raw_top=top,
            scores={p:dict(z=round(v[0],5),matches=v[2],pairs=v[3]) for p,v in scores.items()})
    write('diplomatic',results)
    write('geometry',dict(addr=addr,interior_lengths=lengths))
    # Grader only: key letters name rows in pairs. Normalize I/J and U/V.
    alphabet='abcdefghiklmnopqrstuwxyz'
    phrase='sic alter iason aurea felici portabis uellera colcho'.replace(' ','')
    row_codes=[alphabet.index(c)//2 for c in phrase]
    assert len(row_codes)==45
    write('key_grade',dict(effective_period=fundamental(row_codes),phrase_length=len(phrase),distinct_used=len(set(row_codes)),
          cyclic_disagreements={p:sum(x!=row_codes[(i+p)%len(row_codes)] for i,x in enumerate(row_codes)) for p in (1,3,5,9,15,45)}))
def write(name,data):
    file=OUT/(name+'.json')
    raw=(json.dumps(data,indent=2)+'\n').encode()
    if file.exists():
        assert raw==file.read_bytes(),file
    else:
        file.write_bytes(raw)
if __name__=='__main__':
    main()

