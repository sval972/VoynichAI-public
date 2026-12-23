"""Second transcription of the Java implementation, for strict input only."""
from itertools import product
from pathlib import Path
from hashlib import sha256
import re
from tools.slot_space_models import slot_reader,convert
from tools.slot_space_study import assess

JAVA=Path('literature/raw/campaign_w1/slots/SlotAlphabet.java')

def java_reader(text):
    assert sha256(JAVA.read_bytes()).hexdigest()=='27042a6e396afc357fa9d121f9e6e995c0f50a74fa9128ac684d8dfe0663a9e1'
    source=JAVA.read_text('utf8')
    groups=re.findall(r'(?:new ArrayList<String>\(\);)(.*?)SLOTS.add\(p\);',source.split('static {',1)[1],re.S)[:12]
    assert len(groups)==12
    groups=[re.findall(r'p.add\("(.*?)"\)',g) for g in groups]
    mapped=text
    for a,b in re.findall(r'txt = txt.replace\("(.*?)", "(.*?)"\);',source.split('public static String fromEva(String txt)',1)[1].split('return txt;',1)[0]):
        mapped=mapped.replace(a,b)
    if not mapped or any(c not in set(sum(groups,[])) for c in mapped):return None
    widths={v:len(s) for s,v in (('iii','U'),('ii','J'),('eee','B'),('ee','E'),('ch','C'),('sh','S'),
        ('ckh','K'),('cth','T'),('cfh','F'),('cph','P'))}
    def take(t):
        used=0
        for g in groups:
            for x in g:
                if t[used:].startswith(x):
                    used+=len(x)
                    break
        return used
    cut=take(mapped)
    if cut==len(mapped):return 0
    if min(cut,len(mapped)-cut)>1 and take(mapped[cut:])==len(mapped)-cut:
        return sum(widths.get(c,1) for c in mapped[:cut])
    return None

def tests():
    specimens=['qodyqody','qody','ckh','g','eeedy','eeeeee','iiii','qodychdy']
    specimens+=[''.join(x) for n in range(1,5) for x in product('qoyd',repeat=n)]
    for s in specimens:assert slot_reader(s)[0]==java_reader(s)
    assert slot_reader('qodyqody')[0]==4 and slot_reader('qody')==(0,[2])
    assert 1 not in convert('ckh')[1] and java_reader('gh') is None
    rows=[dict(sheet=str(i%2),gold=y,slot=ans,known=False,cross=False,alternatives=[],
        input_id='same',**{m:(1.,2) for m in ('SPELL','EDGE','LENGTH')})
        for i,(y,ans) in enumerate(((0,None),(0,2),(3,2),(2,2)))]
    o=assess(rows)
    assert o['irreducible_errors']==2 and o['rivals']['SPELL']['exact']==0 and o['parser']['wrong_cut']==1
    return len(specimens)

if __name__=='__main__':print(tests(),'parser checks and cost/tie checks passed')
