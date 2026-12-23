"""Endpoint-balanced complete-line orientation under shared boundary nuisances."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1535_math as core
from tools.E1520 import base,archive,encode,compare
from tools.E1519_cost import working_set
OUT='results/E1535';REG='data/metadata/E1535_registration.json';PROTOCOL='experiments/E1535_ENDPOINT_BALANCED_LINES_PROTOCOL.md'
SOURCES={ph:{f'results/E1504/{ph}.json.gz':h} for ph,h in [('producer','a53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4'),('auditor','35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e')]}


def project(d,split,folds,audit,budget,checkpoint):
    features=d['features'];flags=[x['flags'] for x in features];assert len({r['word_digest'] for r in features})==len(features);assert all(type(x['length']) is int and 1<=x['length']<=128 and type(x['flags']) is int and 0<=x['flags']<=3 for x in features)
    rows=[];seen=set();loci=set();pages=defaultdict(list)
    for row in d['rows']:
        budget();g=row['group'];assert split[g]['split']=='train' and row['page'] in split[g]['pages'] and row['fold']==folds[g] and row.get('analysis_role','train')=='train';i=row['source_index'];assert type(i)is int and i>=0 and i not in seen and row['locus'] not in loci;seen.add(i);loci.add(row['locus']);states=row['states'];lengths=row['lengths'];assert 2<=len(states)<=63 and len(states)==len(lengths) and all(type(x)is int and 0<=x<len(features) for x in states);assert lengths==[features[x]['length'] for x in states]
        a=core.current(states,flags,audit);assert a==-core.current(list(reversed(states)),flags,audit);r={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest','states','lengths')};r.update(first_word_id=states[0],last_word_id=states[-1],junctions=len(states)-1,raw_current=a);rows.append(r);pages[r['page']].append(r)
    blocks=[];dispositions={};page_graphs=[]
    for page,rs in sorted(pages.items()):
        budget();assert len({r['group'] for r in rs})==1;by={r['source_index']:r for r in rs};edges={i:(r['first_word_id'],r['last_word_id']) for i,r in by.items()};selfids=[i for i,(a,b) in edges.items() if a==b]
        for i in selfids:dispositions[i]='SELF_ENDPOINT_UNTESTED'
        chosen,trees=core.cycles([(i,a,b) for i,(a,b) in edges.items()],audit)
        for i in trees:dispositions[i]='REMAINING_UNDIRECTED_FOREST'
        for ids in chosen:
            admitted=core.balanced(ids,edges);assert admitted==core.balanced(ids,{i:(b,a) if i in ids else (a,b) for i,(a,b) in edges.items()});selected=[by[i] for i in ids];group=selected[0]['group'];b=dict(page=page,group=group,source_indices=ids,endpoint_edges=[[i,*edges[i]] for i in ids],balanced=admitted,current=sum(r['raw_current'] for r in selected),junctions=sum(r['junctions'] for r in selected),wordcounts=[len(r['states']) for r in selected]);blocks.append(b)
            for i in ids:assert i not in dispositions;dispositions[i]='ADMITTED_BALANCED_CYCLE' if admitted else 'UNBALANCED_CYCLE_UNTESTED'
            checkpoint(dict(stage='CYCLE_CLASSIFIED',block=b))
        page_graphs.append(dict(page=page,cycles=chosen,remaining_forest=trees,self_endpoint_lines=sorted(selfids)))
    assert set(dispositions)==seen;selected=[b for b in blocks if b['balanced']];variable=[b for b in selected if b['current']!=0];groups=sorted({b['group'] for b in variable});support=dict(original_lines=len(rows),original_tailwords=sum(len(r['states']) for r in rows),original_junctions=sum(r['junctions'] for r in rows),original_groups=len({r['group'] for r in rows}),undirected_cycles=len(blocks),balanced_cycles=len(selected),balanced_lines=sum(len(b['source_indices']) for b in selected),balanced_junctions=sum(b['junctions'] for b in selected),variable_blocks=len(variable),variable_groups=groups,passes=len(variable)>=8 and len(groups)>=3)
    return dict(features=features,rows=rows,page_graphs=page_graphs,cycles=blocks,dispositions=[[i,k] for i,k in sorted(dispositions.items())],support=support)


def analyze(d,audit):
    selected=[b for b in d['cycles'] if b['balanced']];summary=core.summarize(selected,audit);groups={g:dict(blocks=0,selected_lines=0,junctions=0,current=0) for g in sorted({r['group'] for r in d['rows']})}
    for b in selected:
        r=groups[b['group']];r['blocks']+=1;r['selected_lines']+=len(b['source_indices']);r['junctions']+=b['junctions'];r['current']+=b['current']
    for g,r in groups.items():r['rate_exact']=str(F(1000*r['current'],r['junctions'])) if r['junctions'] else None
    return d|dict(summary=summary,group_contributions=groups)


def decision(views):
    if all(F(v['summary']['rate_exact'])>10 and F(v['summary']['upper_exact'])<=F(1,100) for v in views.values()):return 'POSITIVE_ENDPOINT_BALANCED_DIRECTION'
    if all(F(v['summary']['rate_exact'])<-10 and F(v['summary']['lower_exact'])<=F(1,100) for v in views.values()):return 'NEGATIVE_ENDPOINT_BALANCED_DIRECTION'
    return 'UNRESOLVED'


def evaluate(container,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];views={v:project(container['views'][v],split,folds,audit,budget,lambda r:checkpoint(r|dict(view=v))) for v in base.VIEWS};assert [(r['support']['original_lines'],r['support']['original_tailwords'],r['support']['original_groups']) for r in views.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(v['support']['passes'] for v in views.values()):return dict(outcome='UNASSESSABLE_ENDPOINT_CYCLE_SUPPORT',views=views)
    views={v:analyze(d,audit) for v,d in views.items()};return dict(outcome=decision(views),views=views)


def selfcheck():
    import copy
    words=['a','q','y','qy'];features=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=int(w.startswith('q'))+2*int(w.endswith('y'))) for w in words];rows=[];split={};folds={}
    for block in range(8):
        g='g'+str(block%3);page=g+'r';split[g]=dict(split='train',pages=[page]);folds[g]=0
        for states in ([0,2],[2,1],[1,0]):
            i=len(rows);rows.append(dict(source_index=i,locus='owned.'+str(i),page=page,group=g,fold=0,states=states,lengths=[features[x]['length'] for x in states],tail_digest=sha256(encode(states)).hexdigest()))
    outputs=[]
    for audit in (False,True):
        p=project(dict(features=features,rows=rows),split,folds,audit,lambda:None,lambda r:None);assert p['support']['passes'] and p['support']['variable_blocks']==8;outputs.append(analyze(p,audit))
    compare(*outputs);compare(outputs[0],json.loads(encode(outputs[0])));assert decision({'a':outputs[0],'b':outputs[1]})=='POSITIVE_ENDPOINT_BALANCED_DIRECTION' and outputs[0]['summary']['upper_exact']=='1/256'
    reverse=[r|dict(states=r['states'][::-1],lengths=r['lengths'][::-1]) for r in rows];opposite=analyze(project(dict(features=features,rows=reverse),split,folds,False,lambda:None,lambda r:None),False);assert decision({'a':opposite,'b':opposite})=='NEGATIVE_ENDPOINT_BALANCED_DIRECTION';assert opposite['page_graphs']==outputs[0]['page_graphs']
    for change in ('role','fold','duplicate','flags'):
        rr=copy.deepcopy(rows);ff=copy.deepcopy(features)
        if change=='role':rr[0]['analysis_role']='validation'
        if change=='fold':rr[0]['fold']=1
        if change=='duplicate':rr[1]['source_index']=rr[0]['source_index']
        if change=='flags':ff[0]['flags']=4
        try:project(dict(features=ff,rows=rr),split,folds,False,lambda:None,lambda r:None)
        except AssertionError:pass
        else:raise AssertionError('bad role/fold/ID/flag accepted '+change)
    return dict(native_projection_selection_exact_replay=True,supported_eight_blocks_three_groups=True,full_JSON_roundtrip=True,positive_negative_decisions=True,exact_1_in_256_tail=True,allrow_dispositions=True,role_fold_duplicate_flag_refusal=True)


def main(audit,qualify):
    if qualify:
        checks=selfcheck();base.write(OUT+'/owned_pipeline_qualification.json',checks|dict(source_reads=0));print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);allowed=SOURCES[ph];assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1535.py','tools/E1535_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            source=next(iter(allowed));budget();consumed.append(source);journal.write(json.dumps(dict(path=source,sha256=allowed[source]))+'\n');journal.flush();container=json.loads(archive.read_once(source,allowed[source],cap=64*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<8*1024**2
            result=evaluate(container,audit,budget,checkpoint)
        budget();result=json.loads(encode(result));maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)};maximum=compare(result,base.readgz(path))
        assert len(encode(result))<16*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv)
