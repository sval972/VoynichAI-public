"""Present only verified exact receipts, with all deletions and support."""
import json,hashlib,sys,io,csv
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'reports/repeat_allocation'
def read(f):return json.loads((P/f).read_bytes())
def pin(f,data):
    p=P/f
    if p.exists():assert p.read_bytes()==data.encode()
    else:
        with p.open('xb') as out:out.write(data.encode())
def report():
    for f,h in read('run/audit.json').items():assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h
    runs=read('run/paths.json')
    rates=read('run/means.json')
    counts=read('counts.json')
    fmt=lambda v:format(float(F(v)),'.5f')
    out=io.StringIO(newline='')
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['panel','version','component','scope','which','links','variable_links','sheets','variable_sheets','min_per_100','max_per_100'])
    for f,ds in rates.items():
        for m,measures in ds.items():
            for b,x in measures.items():
                for scope in ('overall','splits','omit_sheet','omit_quire','sheets'):
                    for key,v in (x[scope].items() if scope!='overall' else [('all',x[scope])]):
                        assert v
                        w.writerow([f,m,b,scope,key,*v[2:],fmt(v[0]),fmt(v[1])])
    pin('contrasts.csv',out.getvalue())
    tabs=['# E2418 | Verified counts and losses','','[Decision](../E2418_REPEAT_DECISION.md) · [All estimates and every omission](contrasts.csv) · [Exact fractions](run/means.json). Per 100 linked pairs with sheets equally weighted unless specified. Variable means the endpoint can take at least two different values. The common panel keeps only pairs where both lines have identical character streams across readings. An unchanged result in IT optional reflects zero doubtful cuts in the linked IT rows.','',
          '|Panel|Reading|Raw A over links|A|L|P|','|---|---|---:|---:|---:|---:|']
    for f in rates:
        for m in ('IT','ZL'):
            a=defaultdict(lambda:[0,0,0,0])
            for r in runs:
                for t in r[f]:
                    for j,u in enumerate([t['end']-t['begin'],*map(F,t['sums'][m][3])]):a[r['sheet']][j]+=u
            A,L,B=[100*sum(z[j]/z[0] for z in a.values())/len(a) for j in (1,2,3)]
            for name,k in zip(('order','allocation','total'),(A-L,L-B,A-B)):
                assert F(rates[f][m][name]['overall'][0])==k
            tabs.append('|'+ '|'.join([f,m,str(sum(z[1] for z in a.values())),fmt(A),fmt(L),fmt(B)])+'|')
    for f in rates:
        tabs+=['',f'## {f}','','Ranges describe version choices. Last columns are the least lower bounds under exclusions. The two split rows are given as columns, recomputing the sheet denominators for that split.','',
        '|Family|Endpoint|Overall|Variable links / sheets|TRAIN|VAL|Least after one sheet|Least after one gathering|','|---|---|---:|---:|---:|---:|---:|---:|']
        for m in ('IT','ZL','IT_optional','ZL_optional','joint'):
            for k in ('order','allocation','total'):
                d=rates[f][m][k]
                def interval(v):return fmt(v[0]) if v[0]==v[1] else fmt(v[0])+' to '+fmt(v[1])
                def smallest(s):
                    val,h=min((F(v[0]),h) for h,v in d[s].items())
                    return fmt(val)+' ('+h+')'
                tabs.append('|'+ '|'.join([m,k,interval(d['overall']),str(d['overall'][3])+' / '+str(d['overall'][5]),
                    *(interval(d['splits'][s]) for s in ('train','validation')),smallest('omit_sheet'),smallest('omit_quire')])+'|')
    tabs+=['','## Denominators before measurement','','[Row reasons, ordered offsets and runs](counts.json) · [Version paths and run-local identity codes](run/paths.json) · [Audit bindings](run/audit.json). In the paths file each segment spans links begin through end−1. For each family and endpoint (order, allocation, total) the two paths give minimizing and maximizing version indices respectively. Only anchors have a fourth sums entry, raw A, L and P. In the exact means file each rate list contains the low and high fractions, links, variable links, sheets, variable sheets.','',
           '|Level|Linked lines|Shared streams|IT / ZL doubtful cuts|Versions|Runs|Links|Both streams shared|Alternative spacing|State pairs|',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for group,t in counts['summary'].items():
        s=Counter(t)
        tabs.append('|'+ '|'.join(map(str,[group,s['linked_lines'],s['identical_lines'],str(s['IT_doubt'])+' / '+str(s['ZL_doubt']),s['versions'],s['runs'],s['links'],s['identical_links'],s['variable'],s['states']]))+'|')
    pin('TABLES.md','\n'.join(tabs)+'\n')
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.no_site
    report()
