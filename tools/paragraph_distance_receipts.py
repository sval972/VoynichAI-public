"""Filename-only erratum. The original scripts, input, seeds, and starts remain unchanged."""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance_cases as q

def receipt(k):
    return 'geometry_draws' if k=='geometry' else k

def check():
    assert len({receipt(k) for k in q.ARMS}|{'farmer','geometry','development','binding','inventory','discordant_joins'})==10
    assert list(map(receipt,q.ARMS))==['geometry_draws','drift','copy','reset']
    assert q.pins()==q.fetch('binding')
    for k,digest in zip(['drift','copy','reset','farmer'],[
        '156adc70306f4f0dc0449a613c79e5897c29b50efd5ca0a74f00fedab999f127',
        '041e3801a48a948eae88e55a3e365a3c092cd97359e642ab61aeed54d4951e5a',
        '6ef542a017de376e1dd6f21bd1fc4f656e9ce04d4596244ba317789ccb2fe992',
        'de8c64673f4498305633b28664ff695009815dd07f8fa412220be895f6059979']):
        assert hashlib.sha256((q.p.OUT/(k+'.json')).read_bytes()).hexdigest()==digest
    for k in (*q.ARMS,'farmer'):
        assert (q.p.OUT/(k+'.start')).read_text().strip()==hashlib.sha256(q.PIN.read_bytes()).hexdigest()

def start(k):
    assert not (q.p.OUT/(k+'.json')).exists()
    with (q.p.OUT/(k+'.start')).open('xb') as f:
        f.write((hashlib.sha256(q.PIN.read_bytes()+Path(__file__).read_bytes()).hexdigest()+'\n').encode())

def simulation():
    start(receipt('geometry'))
    save=q.p.save
    def result(k,v):
        assert k=='geometry' and len(v)==20
        save(receipt(k),v)
    q.p.save=result
    try:
        q.cases('geometry')
    finally:
        q.p.save=save
    check()

def development():
    # Identical development check and calculation, only the list lookup has a distinct name.
    for k in q.ARMS:
        assert len(q.fetch(receipt(k)))==20
    assert q.fetch('farmer')['true']['rows']>0
    assert (q.p.OUT/'geometry_draws.start').read_text().strip()==hashlib.sha256(q.PIN.read_bytes()+Path(__file__).read_bytes()).hexdigest()
    start('development')
    rows,bank=q.p.project(q.p.src.read(),True)
    q.replay(rows)
    v={w:[r for r in rows if r.view==w] for w in q.VIEWS}
    joined=set.intersection(*(set(q.a.eligible(g)) for g in v.values()))
    assert len(joined)==728==q.fetch('inventory')['comparison']['identical_mark']
    out={}
    for k,g in v.items():
        out[k]=dict(all=q.analyze(g,bank),common=q.analyze(g,bank,joined))
    q.p.save('development',out)
    for w in q.VIEWS:
        print(w,out[w]['all']['exact']['means'],out[w]['all']['exact']['call'])

if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site and len(sys.argv)==2):
        raise SystemExit(2)
    check()
    {'check':lambda:print('paths distinct, inputs and starts intact'),'geometry_draws':simulation,'development':development}[sys.argv[1]]()
