"""Render audited E2421 outputs only. No source or score generation."""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json,random,sys
P=Path(__file__).resolve().parents[1]/'reports/unseen'
def read(p):return json.loads(p.read_bytes())
def fmt(x):
    return f'{x:.6f}' if isinstance(x,float) else str(x)
def span(xs):
    x=list(xs)
    return f'{fmt(min(x))} to {fmt(max(x))}'
def emit(head,rows):
    add('|'+head+'|')
    add('|'+'---|'*(1+head.count('|')))
    for row in rows:
        assert len(row)==head.count('|')+1
        add('|'+'|'.join(map(fmt,row))+'|')
    add('')
def panel(case,name,f,op):
    arm=name.split('-')[1]
    w=name.split('-')[0]
    v=op[arm][w]
    s=v['summary']
    add('## '+case+' '+name+'\n')
    add('Questions, lexical pairs, centers, reused centers, maximum reuse, lines, sides, disjoint pairs and sheets respectively\n')
    emit('N|Types|Centers|Reuse|Max|Lines|Sides|Disjoint|Sheets',[[s[k] for k in 'questions lexical centers repeated max_reuse lines sides disjoint sheets'.split()]])
    add('Original split counts '+str(s['splits'])+'. Gathering counts '+str(s['gatherings'])+'.\n')
    if not v['ok']:
        add('Counts only. Insufficient breadth.\n')
        return
    d=read(f/(name+'.json'))
    main=d['summary']['all']
    assert main['n']==s['questions']
    # Verify raw path denominators and resampling from independently audited sheet means.
    z=Counter()
    for fold in range(5):
        rec=json.loads(gzip.decompress((f/f'{name}-{fold}.gz').read_bytes()))
        for p in rec['pred']:
            assert 0<=p['zero']<=p['cells']==2*len(p['degree'])
            z.update({'empty':p['zero'],'all':p['cells']})
    assert [z['empty'],z['all']]==d['zero_cells']
    rng=random.Random(f'unseen/{case}/{w}/{arm}/bootstrap')
    h=sorted(d['sheet'])
    samples={k:[] for k in ('accuracy','equal','pooled')}
    for _ in range(2000):
        idx=Counter(h[int(rng.random()*len(h))] for _ in h)
        for k,x in samples.items():
            x.append(sum(n*d['sheet'][j][k] for j,n in idx.items())/len(h))
    for k,x in samples.items():
        x.sort()
        assert all(abs(a-b)<1e-10 for a,b in zip([x[49],x[-51]],d['bootstrap'][k],strict=True))
    keys='n sheets accuracy shape_accuracy confidence equal pooled beats tie zero shape_zero no_path'.split()
    emit('Subset|N|Sheets|Accuracy|Pooled accuracy|Confidence|vs half|vs pool|Wins|Tie|Zero|Pool zero|No path',
         [[k,*[b[i] for i in keys]] for k,b in d['summary'].items()])
    add(f"Raw ties {int(d['raw_ties'])}. Empty candidate-to-clue paths {d['zero_cells'][0]} of {d['zero_cells'][1]}. Largest single losses as signed gains vs half and pool {fmt(d['min_gain'][0])}, {fmt(d['min_gain'][1])}.\n")
    emit('Group|Accuracy|vs half|vs pool',[[k,*[span(x[t] for x in d[k].values()) for t in ['accuracy','equal','pooled']]] for k in ('sheet','gathering','delete_sheet','delete_gathering')]+[['Resampling',*[span(d['bootstrap'][k]) for k in ['accuracy','equal','pooled']]]])
    emit('Fold|N|Rows|Movable|Moved|Mass|Movable mass|Moved mass|Changed',
        [[i,s['folds'].get(str(i),0),m['rows'],m['movable'],span(x[0] for x in m['draws']),m['mass'],m['movable_mass'],span(x[1] for x in m['draws']),span(m['changed'])] for i,m in enumerate(d['movement'])])
    columns[case+' '+name]=main['gains']
    assert len(main['gains'])==39
    add('Checks '+str(d['flags'])+'.\n')

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['check'])
    columns={}
    lines=[]
    add=lines.append
    add('# E2421 | Verified development and readable panels\n')
    add('Read [the decision](../E2421_UNSEEN_NEIGHBORS_DECISION.md) and [freeze](../../experiments/E2421_UNSEEN_NEIGHBORS.md) first. Bits per question, positive favors exact clues. Pool means pooled clue spellings. Confidence is mean larger assignment probability. Wins count improvements over 39 disruptions. Zero is the mean proportion of empty path cells in a question. No path means all cells empty. Metrics except raw counts have equal sheet weight, with weights normalized within the indicated subset. Common positions are index matches. Low, mid and high refer to confidence below .60, .60 to below .75, and .75 or above. Scarce means any clue occurred at most twice in training. Reuse counts distinct centers offered more than once.\n')
    add('Ranges give extrema of individual sheet and gathering means, then the means after deleting one, then the fixed-prediction central 95% whole-sheet resampling range. Mass counts directed links. Changed counts log odds changes in a fold. Movement ranges cover all draws.\n')
    for case in ('native','Latin','Gothic'):
        f=P/case
        a=read(f/'audit.json')
        assert a['hashes']=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in f.iterdir() if p.name!='audit.json'}
        op=read((P if case=='native' else f)/'support.json')
        for k,b in a['verdict'].items():
            panel(case,k,f,op)
            if b!=None:assert b==all(read(f/(k+'.json'))['flags'].values())
    add('## Gain over each disruption in bits\n')
    emit('Draw|'+'|'.join(columns),[[j,*v] for j,v in enumerate(zip(*columns.values(),strict=True))])
    b=('\n'.join(lines)+'\n').encode()
    path=P/'TABLES.md'
    if len(sys.argv)==1:
        with path.open('xb') as f:f.write(b)
    assert path.read_bytes()==b
    print('Tables verified',len(columns))
