"""Owned strict-capsule and zero-callback controls in the actual interpreter."""
import copy
from tools import E1087_io as io
from tools.E1087_runtime import schema,gate,gated,context
def run():
    name=context();other='bundled'if name=='controller'else'controller';root=io.BASE+'/owned';own=io.read(root+'/'+name+'_context.json')['capsule'];opposite=io.read(root+'/'+other+'_context.json')['capsule'];checks=0;entered=[]
    def callback():entered.append(True);return 'OWNED_MARKER'
    v=gated(own,name,callback);assert v['gate_pass']and v['callback_entries']==1 and v['value']=='OWNED_MARKER'and len(entered)==1;checks+=1
    cases=[]
    for key,value in [('context',True),('context','unknown'),('interpreter',1),('interpreter_SHA256',False),('interpreter_SHA256','G'*64),('records',None),('records',[])]:
        c=copy.deepcopy(own);c[key]=value;cases.append(c)
    for key,value in [('path',None),('path',''),('sha256',True),('sha256','Z'*64)]:
        c=copy.deepcopy(own);c['records'][0][key]=value;cases.append(c)
    c=copy.deepcopy(own);c['records'].append(c['records'][0]);cases.append(c)
    c=copy.deepcopy(own);c['records'].reverse();cases.append(c)
    for c in cases:
        try:schema(c);accepted=True
        except Exception:accepted=False
        assert not accepted;checks+=1
    dropped=copy.deepcopy(own);dropped['records'].pop(next(i for i,v in enumerate(dropped['records'])if v['path']!=dropped['interpreter']))
    changed=copy.deepcopy(own);next(v for v in changed['records']if v['path']!=changed['interpreter'])['sha256']='0'*64
    for cap in [opposite,dropped,changed]:
        before=len(entered);r=gated(cap,name,callback);assert r['gate_pass']is False and r['callback_entries']==0 and r['value']is None and len(entered)==before;checks+=1
    assert len(entered)==1;return dict(status='PASS',context=name,checks=checks,negative_callbacks=0,positive_callbacks=1,actual_source_APIs=0)
