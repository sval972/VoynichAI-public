"""Read-only independent recomputation of scores and decision from saved assignments."""
import sys,json,hashlib,math,gzip,statistics
from pathlib import Path
from collections import Counter,defaultdict
P=Path(__file__).resolve().parents[1]/'reports/unseen'
def verify(panel,folder,name,common):
    out=json.loads((folder/(name+'.json')).read_bytes())
    positions={str(e):[e,h,k,l] for e,h,k,l,w,t in panel['positions']}
    deg=Counter(str(i) for e,h,k,l in positions.values() for i in e)
    groups=defaultdict(lambda:defaultdict(list))
    total=rawties=0
    lost=[0,0]
    moved=[]
    for fold in range(5):
        file=folder/f'{name}-{fold}.gz'
        s=json.loads(gzip.decompress(file.read_bytes()))
        d=json.loads(gzip.decompress((folder/f'{name}-{fold}-labels.gz').read_bytes()))
        assert d['sha']==hashlib.sha256(file.read_bytes()).hexdigest()
        changes=Counter()
        for p,a,e in zip(s['pred'],d['answers'],d['indices'],strict=True):
            _,h,k,label=positions.pop(str(e))
            assert k==fold
            values=p['log_odds']
            for j,v in enumerate(values[2:]):
                changes[j]+=int(abs(v-values[0])>1e-12)
            logs=[math.log2(1+2**(v if not a else -v)) for v in values]
            tie=abs(values[0])<=1e-12
            acc=lambda x:.5 if abs(x)<=1e-12 else int((x>0)==a)
            cert=1/(1+2**-abs(values[0]))
            z=[acc(values[0]),int(tie),1-logs[0],logs[1]-logs[0],acc(values[1]),p['zero']/p['cells'],
               p['shape_zero']/p['cells'],cert,int(p['zero']==p['cells'])]+[x-logs[0] for x in logs[2:]]
            rawties+=tie
            lost=[min(t,v) for t,v in zip(lost,z[2:4])] if total else z[2:4]
            total+=1
            wt=1/max(deg[str(i)] for i in e)
            for tag in ['all',label,'scarce' if min(p['degree'])<3 else 'common_clues',
                        'high' if cert>=.75 else 'mid' if cert>=.6 else 'low',
                        *(['common_positions'] if str(e) in common else [])]:
                groups[tag][h].append((wt,z))
        assert [changes[j] for j in range(39)]==out['movement'][fold]['changed']
        moved.append(sum(changes.values()))
    assert not positions and rawties==out['raw_ties']
    def close(x,y):assert len(x)==len(y) and max(abs(a-b) for a,b in zip(x,y))<1e-9
    close(lost,out['min_gain'])
    def compare(avg,d):
        close(avg,[d[k] for k in ('accuracy','tie','equal','pooled','shape_accuracy','zero','shape_zero','confidence','no_path')]+d['gains'])
    def subset(s):return [sum(v)/len(v) for v in zip(*s)]
    assert groups.keys()==out['summary'].keys()
    for tag,hs in groups.items():
        by={}
        for h,p in hs.items():
            denom=sum(r for r,z in p)
            by[h]=[sum(r*v for r,v in zip((r for r,z in p),col))/denom for col in zip(*(z for r,z in p))]
        assert sum(map(len,hs.values()))==out['summary'][tag]['n']
        compare(subset(by.values()),out['summary'][tag])
        if tag=='all':all_sheets=by
    tests=[]
    for h,v in all_sheets.items():
        compare(v,out['sheet'][h])
        t=subset([x for k,x in all_sheets.items() if k!=h])
        compare(t,out['delete_sheet'][h])
        tests.append(min(t[2:4]))
    for q in {x.partition('-')[0] for x in all_sheets}:
        for b in (True,False):
            compare(subset([x for k,x in all_sheets.items() if k.startswith(q+'-')==b]),
                    out['gathering' if b else 'delete_gathering'][q])
    z=subset(all_sheets.values())
    flags=dict(acc=z[0]>=.55,equal=z[2]>=.01,pooled=z[3]>=.01,drops=min(tests)>0,
               disrupt=sum(x>1e-12 for x in z[9:])>=38,changed=min(moved)>0)
    assert flags==out['flags']
    return all(flags.values())
def audit(case):
    folder=P/case
    panels=json.loads(((P if case=='native' else folder)/'support.json').read_bytes())
    verdict={}
    for arm,views in panels.items():
        both=set.intersection(*({str(t[0]) for t in views[w]['positions']} for w in ('IT','ZL')))
        for w in ('IT','ZL'):
            name=w+'-'+arm
            if views[w]['ok']:verdict[name]=verify(views[w],folder,name,both)
            else:
                assert not (folder/f'{name}.json').exists()
                verdict[name]=None
    evidence=dict(verdict=verdict,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                    for f in sorted(folder.iterdir()) if f.name!='audit.json'})
    path=folder/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==evidence
    else:
        with path.open('xb') as f:f.write((json.dumps(evidence,sort_keys=True,indent=1)+'\n').encode())
    print(case,'verified',verdict)
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in [['native'],['Latin'],['Gothic']]
    audit(sys.argv[1])
