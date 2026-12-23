"""Page-adjusted one-edit family concentration, frozen TRAIN execution."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1526_math as core
from tools.E1520 import base,archive,encode,compare,SOURCES as PREVIOUS_SOURCES
from tools.E1519_cost import working_set
OUT='results/E1526';REG='data/metadata/E1526_registration.json';PROTOCOL='experiments/E1526_PAGE_LINE_FAMILY_PROTOCOL.md'
SOURCES={p:h for p,h in PREVIOUS_SOURCES.items() if '/E1165/' in p}


def boot(values,junctions,audit,seed):
    groups=[dict(group=g,gain_bits=float(1000*values[g]),glyphs=junctions[g]) for g in sorted(junctions)]
    return (base.reference_bootstrap if audit else base.bootstrap)(groups,seed)


def analyze(rows,audit,seed,budget,checkpoint,draws=199):
    page=core.Pool(rows,'page',audit);group=core.Pool(rows,'group',audit);cells=core.specs(rows)
    actual=[];ep=[];eg=[];js=defaultdict(int);gs={k:defaultdict(F) for k in ('line','page','group')}
    records=[]
    for r,ws in rows:
        budget();l=core.inventory(ws,audit);p=page.expected(r,ws,'page');g=group.expected(r,ws,'group');assert l-g==(l-p)+(p-g)
        actual.append(l);ep.append(p);eg.append(g);js[r['group']]+=len(ws)-1
        for k,x in zip(gs,(l,p,g),strict=True):gs[k][r['group']]+=x
        record=dict(identity=r,tail_words=ws,junctions=len(ws)-1,line_exact=str(l),page_exact=str(p),group_exact=str(g));records.append(record);checkpoint(dict(stage='LINE_READY',row=record))
    references=[];plans=[];hashes=[];group_refs=[]
    for d in range(draws):
        budget();words,plan=core.allocate(rows,cells,seed+1000+d,audit);values=[core.inventory(w,audit) for w in words];totals=defaultdict(F)
        for (r,_),x in zip(rows,values,strict=True):totals[r['group']]+=x
        digest=sha256(encode([[r['source_index'],w] for (r,_),w in zip(rows,words,strict=True)])).hexdigest()
        references.append(list(map(str,values)));plans.append(plan);hashes.append(digest);group_refs.append(dict(totals));checkpoint(dict(stage='COHORT_COMPLETE',draw=d,seed=seed+1000+d,hash=digest,groups={g:str(x) for g,x in sorted(totals.items())}))
    variable_lines=sum(len({str(a),*(ref[i] for ref in references)})>1 for i,a in enumerate(actual))
    variable_groups=[g for g in sorted(js) if len({str(gs['line'][g]),*(str(x[g]) for x in group_refs)})>1]
    support=dict(lines=len(rows),tail_words=sum(len(ws) for _,ws in rows),groups=len(js),variable_lines=variable_lines,variable_groups=variable_groups,passes=variable_lines>=30 and len(variable_groups)>=10)
    result=dict(support=support,records=records,cells=[dict(key=c,slots=slots) for c,slots in cells],seed=seed,donor_plans=plans,cohort_hashes=hashes,reference_line_exact=references,reference_group_exact=[{g:str(x) for g,x in sorted(d.items())} for d in group_refs],groups={g:dict(junctions=n,**{k:str(v[g]) for k,v in gs.items()}) for g,n in sorted(js.items())})
    return result,gs,js,group_refs


def population(ready,audit):
    views={}
    for i,(v,(r,gs,js,refs)) in enumerate(ready.items()):
        residual={g:gs['line'][g]-gs['page'][g] for g in js};secondary={g:gs['page'][g]-gs['group'][g] for g in js};total={g:gs['line'][g]-gs['group'][g] for g in js}
        rates={k:str(core.score(x,js)) for k,x in gs.items()};rates.update(residual=str(core.score(residual,js)),page_group=str(core.score(secondary,js)),line_group=str(core.score(total,js)));assert F(rates['line_group'])==F(rates['residual'])+F(rates['page_group'])
        ranks=core.ranks(core.score(gs['line'],js),[core.score(x,js) for x in refs]);b=boot(residual,js,audit,1526000+10000000*i);assert abs(float(F(rates['residual']))-b['summary']['mean'])<1e-10
        views[v]=r|dict(rates=rates,ranks=ranks,bootstrap=b)
    def all_views(pred):return all(pred(r) for r in views.values())
    outcome='PAGE_ADJUSTED_FAMILY_EXCESS' if all_views(lambda r:F(r['rates']['residual'])>1 and r['bootstrap']['summary']['low']>0 and F(r['ranks']['upper'])<=F(1,100)) else 'PAGE_ADJUSTED_FAMILY_DEFICIT' if all_views(lambda r:F(r['rates']['residual'])<-1 and r['bootstrap']['summary']['high']<0 and F(r['ranks']['lower'])<=F(1,100)) else 'SMALL_PAGE_ADJUSTED_FAMILY_RESIDUAL' if all_views(lambda r:r['bootstrap']['summary']['low']>=-1 and r['bootstrap']['summary']['high']<=1) else 'UNRESOLVED'
    return dict(outcome=outcome,views=views)


def evaluate(read,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for i,v in enumerate(base.VIEWS):
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET);assert [r['source_index'] for r in frame]==sorted(r['source_index'] for r in frame)
        rows=[({k:x for k,x in r.items() if k!='line'},r['line'].split(' ')[1:]) for r in frame]
        assert (len(rows),sum(len(ws) for _,ws in rows),len({r['group'] for r,_ in rows}))==((682,5000,43) if i==0 else (1575,12676,45))
        ready[v]=analyze(rows,audit,1526000+10000000*i,budget,lambda r:checkpoint(r|dict(view=v)))
    if not all(x[0]['support']['passes'] for x in ready.values()):return dict(outcome='UNASSESSABLE_STATISTIC_SUPPORT',views={v:x[0] for v,x in ready.items()})
    return population(ready,audit)


def main(audit):
    ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1526.py','tools/E1526_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<600,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(p):
                budget();assert p in SOURCES and p not in consumed;consumed.append(p);journal.write(json.dumps(dict(path=p,sha256=SOURCES[p]))+'\n');journal.flush();return json.loads(archive.read_once(p,SOURCES[p],cap=8*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<32*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(SOURCES);budget();maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<64*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv)
