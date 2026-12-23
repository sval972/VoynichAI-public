from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR142_contract import validate,span
from tools.LR142_reference import reference_validate,reference_span
(R/'results/LR142/v1').mkdir(parents=True,exist_ok=False)
expected=json.loads((R/'data/metadata/LR142_preregistration.json').read_text())['expected_arguments']
calls=[dict(kind='document',args=a) for a in expected]
valid=[calls[:1],calls];out=[]
for c in valid:assert validate(c,expected)==reference_validate(c,expected)==True;out.append(dict(calls=c))
bad=[[],calls*2,calls[::-1],calls[1:],[calls[0],calls[0]],[dict(kind='search',args=expected[0])],[dict(kind='document',args=dict(open=[dict(ref_id='https://help.oclc.org/substituted')],response_length='long'))],[dict(kind='document',args=dict(open=[dict(ref_id=expected[0]['open'][0]['ref_id'])],response_length='short'))],[dict(kind='document',args=dict(click=[dict(ref_id='source',id=1)],response_length='long'))],None]
for c in bad:
    for fn in [validate,reference_validate]:
        try:fn(c,expected)
        except ValueError:pass
        else:raise AssertionError('bad plan')
fixtures=[]
for s,l,a,validity in [('abc','b',None,True),('abc','a',0,True),('abc','c',2,True),('a😀x','😀',1,True),('abcabc','abc',3,True),('aa','a',None,False),('aaa','aa',None,False),('abc','z',None,False),('abc','',None,False),('abc','a',True,False),('abc','a',-1,False),('abc','a',3,False),('abc','b',0,False),('a\u0301','á',None,False),(None,'a',None,False)]:
    f=dict(source=s,literal=l,start=a,valid=validity)
    if validity:f['expected']=span(s,l,a);assert f['expected']==reference_span(s,l,a)
    else:
        for fn in [span,reference_span]:
            try:fn(s,l,a)
            except ValueError:pass
            else:raise AssertionError('bad span')
    fixtures.append(f)
paths=['tools/LR142_contract.py','tools/LR142_reference.py','tools/prepare_LR142_document.py','tools/setup_LR142_wrappers.py','tools/prepare_LR142_doc_00.py','tools/prepare_LR142_doc_01.py','tools/audit_LR142_final.py','tools/freeze_LR142_evidence.py','tools/qualify_LR142_code.py']
q=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',no_network=True,valid_plan_fixtures=out,invalid_plan_fixtures=bad,span_fixtures=fixtures,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},limits='Finite exact request-prefix and codepoint-source-anchor controls only, not technical truth or public access')
with (R/'results/LR142/v1/qualification.json').open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
print('PASS:2valid-prefix/10invalid-plan/15literal-ambiguity-bounds-Unicode controls; no source/network')
