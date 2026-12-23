"""Aggregate-only independent arithmetic. No input adapter or collection mode."""
from collections import Counter
from hashlib import sha256
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]

def check():
    data=(root/'reports/letter_site/opportunities.json').read_bytes()
    assert sha256(data).hexdigest()=='4bc6508cadd22424feb4ba5ff770043c6e0fa0e3321f06d0f9ce250ba6e536ba'
    z=json.loads(data)
    for path,pin in z['binding'].items():
        assert sha256((root/path).read_bytes()).hexdigest()==pin
    d=z['counts']
    assert d['loss']==json.loads((root/'reports/length_stock/common.json').read_bytes())['loss']
    assert sum(sum(c.values()) for c in d['loss'].values())==2979
    add=['rows','near','far','edge_left','edge_right','edge_both']
    def verify(v):
        u=v['eligible']
        assert v['loss'].get('eligible',0)==u['rows'] and u['near']==u['far']==2*u['rows']
        assert u['gatherings']<=u['sheets']<=u['faces']<=u['rows']
        assert u['edge_both']<=min(u['edge_left'],u['edge_right'])
        assert u['edge_left']+u['edge_right']-u['edge_both']<=u['rows']
    def combine(group,v):
        verify(v)
        total=Counter()
        for h in group:
            verify(h)
            total.update(h['loss'])
        assert total==v['loss']
        for k in add:
            assert sum(h['eligible'][k] for h in group)==v['eligible'][k]
    for split,original in d['loss'].items():
        x=sum((Counter(d[k]['split'][split]['loss']) for k in ('strict','spacing')),Counter())
        assert x.pop('equal')==original['admit'] and sum(x.values())==original['unequal']
    for k in ('strict','spacing'):
        v=d[k]
        for g in ('split','sheet','gathering','quality'):combine(list(v[g].values()),v)
        for q,qrows in v['gathering'].items():
            combine([a for h,a in v['sheet'].items() if h.split('-')[0]==q],qrows)
        combine([v['out20'],v['gathering']['q20']],v)
        a=v['eligible']
        assert sum(t['rows'] for t in v['room'].values())==a['rows']
        assert v['room']['4']['rows']==a['edge_left']+a['edge_right']-a['edge_both']
        assert len(v['omit_sheet'])==48 and v['sheet'].keys()<=v['omit_sheet'].keys()
        positive={h:t['eligible'] for h,t in v['sheet'].items() if t['eligible']['rows']}
        def audit(support,u):
            assert len(support)==u['sheets']
            assert len({h.split('-')[0] for h in support})==u['gatherings']
            for j in add+['faces']:assert sum(t[j] for t in support.values())==u[j]
        audit(positive,a)
        audit({h:t for h,t in positive.items() if h.split('-')[0]!='q20'},v['out20']['eligible'])
        for h,u in v['omit_sheet'].items():audit({s:t for s,t in positive.items() if s!=h},u)
        print(k,a['rows'],a['sheets'],a['gatherings'],len(positive),max(t['rows'] for t in positive.values()))
if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['verify']:raise SystemExit('verify only')
    check()
