"""Read-only reconstruction of decision gates. No fresh manuscript projection."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_tables import *
import dl_checkA as A,dl_checkB as B,dl_checkC as C
import mo_capacity as graph
def display():
    text=['# E2440 | Exact conditional results','',
          'Each four-count column gives eligible types, same leaf, other leaf of same physical sheet and different sheets. Bounds, expectation, excess and tail refer only to the rechecked variable cells. Missing variable support is shown by a dash.']
    for w,z in read('outC').items():
        text+=['','## '+w,head('Scope','All','Constant','Forced','Variable','Cells','Min','Max','Mean','Excess per type','Tail')]
        def add(name,u):
            text.append(row(name,show(u['total']),show(u['constant']),u['forced'],show(u['variable']),u['cells'],u['minimum'],u['maximum'],u['expected'],u['gain'] or '—',u['tail'] or '—'))
        add('all',z['all'])
        for k in ['others','by','omit']:
            for h,r in z[k].items():add(k+' '+h,r)
        text.append(head('Class','Group','Status','Rectos','Versos','Observed matches'))
        for i,t in enumerate(read('margins')[w]['cells']):
            text.append(row(i,t['q'],t['kind'],show(t['a']),show(t['b']),z['M'][str(i)]))
    return '\n'.join(text)+'\n'
def checks():
    guard('scope','intake','masks','leafscope')
    for k in 'ABC':
        guard('lock'+k,'pre'+k)
        assert read('audit'+k)['ok'] and (D/('measure'+k+'.start')).is_file()
        assert (D/(k+'.md')).read_text(encoding='utf8')==(AB(k) if k!='C' else display())
    A.controls()
    L,I=data();B.controls()
    for w in W:
        a=read('offers')[w];r=read('outA')[w]
        E={tuple(sorted([a['records'][i]['a'],a['records'][j]['a']])) for i,j in a['edges']}
        graph.check_pack(E,a['packing'])
        for t in r['result'].values():A.gradecheck(a,t,r['offers'],199)
        assert not r['result']['False']['ok']
        b=read('outB')[w]
        B.verify(L,I,b,{int(k):v for k,v in b['termsfull'].items()})
        assert not b['ok']
        c=read('outC')[w];T=read('margins')[w]['cells'];G=read('booksC')[w]
        C.check(T,G)
        m=sum(c['M'][str(i)] for i,v in enumerate(T) if v['kind']=='mobile')
        counts={int(k):v for k,v in G['hist'].items()}
        assert sum(c['M'].values())==c['all']['total'][1] and m==c['all']['variable'][1]
        tail=F(sum(v for k,v in counts.items() if k>=m),sum(counts.values()))
        assert tail==F(c['all']['tail'])
        assert c['gates']==[F(c['all']['gain'])>=F(1,10),20*tail<=1,all(F(c['omit'][h]['gain'])>0 for h in c['by'])]
        assert not any([c['ok'],all(c['gates'])])
        print(w,'three audited misses')
if __name__=='__main__':
    safe()
    if sys.argv[1]=='table':
        with (D/'C.md').open('x',encoding='utf8',newline='\n') as f:f.write(display())
    else:
        assert sys.argv[1]=='check';checks()
