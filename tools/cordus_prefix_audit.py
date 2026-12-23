"""Audit the print prefixes independently of the locked opaque forecasts."""
from collections import Counter
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from cordus_print_control import CACHE, BLOCKS, FIRST, norm, predict

def main():
    rows={i:[ ''.join(e.itertext()).strip() for e in ET.parse(CACHE/f'page{i}.html').iter()
            if e.get('class')=='ocr_line'] for i in range(212,217)}
    sources=[[norm(s) for p,a,b in block for s in rows[p][a:b+1]] for block in BLOCKS]
    # No access to a key in matching: compare reversible equality on a prefix.
    def matches(x,y):
        return len(x)==len(y) and len(set(zip(x,y)))==len(set(x))==len(set(y))
    out=[]
    for i,line in enumerate(FIRST):
        x=norm(line)
        j=min((j for j in range(6) if j!=i),key=lambda j:(abs(i-j),j))
        fits=[(k,s[n+12:n+15],s[n:n+12]) for k in (i,j) for s in sources[k] for n in range(len(s)-11)
              if matches(x[:12],s[n:n+12])]
        tails={tail for _,tail,_ in fits}
        consensus=next(iter(tails)) if len(tails)==1 and len(next(iter(tails)))==3 else ''
        covered=correct=0
        for pos,c in enumerate(consensus):
            forecasts={dict(zip(p,x[:12])).get(c) for _,_,p in fits}
            if len(forecasts)==1 and None not in forecasts:
                covered+=1
                correct+=forecasts=={x[12+pos]}
        out.append(dict(case=i+1,matches=len(fits),correct_recipe_alone={k for k,_,_ in fits}=={i},
                        print_consensus_correct=bool(consensus) and x[12:15]==consensus,
                        correct_consensus_letters=sum(a==b for a,b in zip(consensus,x[12:15])),
                        individually_checkable=covered, individually_confirmed=correct,
                        forecast_letters=len(consensus)))
    # Fully checkable continuation, source absent, noninjective false match, truncation veto.
    # Originally intended as a positive toy; its unique-symbol prefix also
    # matches shifted offsets. Preserve that failed fixture as a veto check.
    assert predict(tuple(range(12)),{1:['abcdefghijklabc']})['status']=='missing or conflicting continuation'
    q=tuple(ord(c) for c in 'aabcadebcdaf')
    assert predict(q,{1:['aabcadebcdafabc']})['status']=='forecast'
    assert predict(q,{1:['aaaaaaaaaaaaaaa']})['status']=='no match'
    assert predict(q,{1:['aabcadebcdafabc','aabcadebcdaf']})['status']=='missing or conflicting continuation'
    assert predict(q,{1:['aabcadebcdafabc'],2:['AABCADEBCDAFABC'.lower()]})['status']=='recipe tie'
    p=Path('results/feasibility/cordus_prefix_audit.json')
    p.write_text(json.dumps(out,indent=1)+'\n','utf8')
    print(out)
if __name__=='__main__': main()
