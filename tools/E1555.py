"""Cross existing common-location fits/readings with full page context."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import inf,isfinite,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1554 as previous,E1551 as common
from tools.E1519_cost import working_set
science,base,archive,encode=previous.science,previous.base,previous.archive,previous.encode
core=previous.core
OUT='results/E1555';REG='data/metadata/E1555_registration.json';PROTOCOL='experiments/E1555_COMMON_AVAILABILITY_PROTOCOL.md'
CANONICAL='results/E1551/producer.json.gz';CANONICAL_SHA='5aadec888480b0b50401cdc2294a62cda51e18bd4de67008a0a9a15328f6a05a'
SOURCES={p:h for p,h in common.SOURCES['producer'].items() if p.endswith('frame.json.gz')}|{CANONICAL:CANONICAL_SHA}

def prepare(frames,canonical,split,folds,audit,owned):
    for v in base.VIEWS:science.prepare(frames[v],canonical['original_fit_barriers'][v],split,folds,audit)
    rows,alignment=common.match(frames,audit);assert alignment==canonical['alignment'];assert alignment['summary']['shared_loci']==679 and alignment['summary']['groups']==43
    if not owned:assert alignment['summary']['common_words']=={'ZL_EVA':4968,'IT_EVA':5023}
    teachers={v:common.source_labels(frames[v],canonical['original_fit_barriers'][v],folds) for v in base.VIEWS};gs={r['group'] for r in rows[base.VIEWS[0]]};labels={g:teachers[base.VIEWS[0]][g] if teachers[base.VIEWS[0]][g]==teachers[base.VIEWS[1]][g] and teachers[base.VIEWS[0]][g] in ('A','B') else None for g in gs};provenance={g:dict(source_labels={v:teachers[v][g] for v in base.VIEWS},common_label=labels[g]) for g in gs};assert provenance==canonical['class_provenance'];snapshots={}
    for v in base.VIEWS:
        snapshots[v]={}
        for f in range(5):
            d=common.snapshot(rows[v],labels,f,audit);stored=canonical['new_fit_records'][v][str(f)];assert d['record']['passes'];assert all(d['record'][k]==stored[k] for k in d['record']);cert=stored['new_lexical_normalization'];assert 0<cert['unseen_gate']<1 and isfinite(cert['bias']) and abs(cert['prior']-float(d['prior']))<1e-12 and abs(cert['gate_mean']-float(d['prior']))<1e-12 and all(abs(x-1)<1e-12 for x in cert['normalizers']);snapshots[v][f]=d
    return rows,alignment,provenance,snapshots

def score(frame,matched,engines,audit,budget,checkpoint):
    selected={r['source_index'] for r in matched};histories=defaultdict(set);groups={};rows=[];contexts=[]
    for raw in sorted(frame,key=lambda r:r['source_index']):
        budget();words=raw['line'].split(' ')[1:];page=raw['page'];before=set(histories[page]);identity={k:raw[k] for k in ('source_index','page','locus','group','fold')};identity.update(words=len(words),tail_digest=sha256(encode(words)).hexdigest())
        if raw['source_index'] not in selected:
            histories[page].update(words);contexts.append(identity|dict(disposition='CONTEXT_ONLY_UNMATCHED',page_history_before_digest=sha256(encode(sorted(before))).hexdigest(),page_history_after_digest=sha256(encode(sorted(histories[page]))).hexdigest()));continue
        engine=engines[raw['fold']];d=core.tail(words,engine,histories[page],budget,encode);seen=before|{words[0]};parents={words[0]}
        for target,w in zip(d['targets'],words[1:],strict=True):
            flags=dict(unfamiliar_to_fitting=w not in engine.V,unseen_to_page=w not in seen,one_substitution_from_earlier_line=any(core.one_substitution(a,w) for a in parents));assert target['event']==int(all(flags.values()));target.update(flags,observed_word_digest=sha256(w.encode('utf8')).hexdigest());seen.add(w);parents.add(w)
        row=identity|dict(disposition='QUERY_COMMON_LOCATION',**d);rows.append(row);g=groups.setdefault(raw['group'],dict(lines=0,opportunities=0,observed_innovation_events=0,upper_expected=0.,component_upper_sums={z:0. for z in core.LABELS}));g['lines']+=1;g['opportunities']+=d['opportunities'];g['observed_innovation_events']+=d['observed_innovation_events']
        if d['upper_expected']:g['upper_expected']=nextafter(g['upper_expected']+d['upper_expected'],inf)
        for target in d['targets']:
            for z,value in target['component_upper'].items():
                if value:g['component_upper_sums'][z]=nextafter(g['component_upper_sums'][z]+value,inf)
        checkpoint({k:row[k] for k in ('source_index','locus','page','group','opportunities','observed_innovation_events','upper_expected','page_history_before_given_digest','page_history_after_digest')})
    for g in groups.values():
        gap=1000*(F(g['observed_innovation_events'])-F.from_float(g['upper_expected']))/g['opportunities'];g.update(gap_bound_fraction=str(gap),gap_lower=science.float_lower(gap),observed_rate=float(F(1000*g['observed_innovation_events'],g['opportunities'])),upper_expected_rate=float(core.I.divide(core.I.positive_mul(core.I.point(1000.),core.I.point(g['upper_expected'])),core.I.point(g['opportunities']))[1]))
    return dict(rows=rows,contexts=contexts,groups=groups,bootstrap=science.exact_bootstrap(groups,1555000,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in rows),opportunities=sum(r['opportunities'] for r in rows),groups=len(groups),context_only_unmatched_lines=len(contexts)),neighbor_work={str(f):dict(parents=len(e.cache),outside_fit_candidates=e.candidates) for f,e in engines.items()})

def decision(cells):
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in cells.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in cells.values());return ('MATCHED_AVAILABILITY_FOUR_CELL_ROBUST_INNOVATION_OBSTRUCTION' if robust else 'MATCHED_AVAILABILITY_COHORT_OBSTRUCTION') if means else 'MATCHED_AVAILABILITY_UNRESOLVED'

def observation_identity(cell):
    keys=('source_index','page','locus','group','fold','words','tail_digest','opportunities','page_history_before_given_digest','page_history_after_digest');targetkeys=('position','current_q_given','observed_word_digest','unseen_to_page','one_substitution_from_earlier_line');return [dict(identity={k:r[k] for k in keys},targets=[{k:t[k] for k in targetkeys} for t in r['targets']]) for r in cell['rows']]

def evaluate(frames,canonical,split,folds,audit,budget,checkpoint,owned=False):
    rows,alignment,labels,snapshots=prepare(frames,canonical,split,folds,audit,owned);cells={};certificates={}
    for v in base.VIEWS:
        engines={};certificates[v]={}
        for f,d in snapshots[v].items():
            budget();stored=canonical['new_fit_records'][v][str(f)];norm=stored['new_lexical_normalization'];models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')};profiles=core.six.Profiles(models,d['prior'],d['classes'],norm['unseen_gate'],audit,budget);science.compare(profiles.certificate,stored['six_profile_certificate']);engines[f]=core.Engine(profiles,d['counts'],audit,budget);certificates[v][str(f)]=dict(snapshot=d['record'],frozen_gate_hex=norm['unseen_gate'].hex(),fitting_vocabulary_digest=sha256(encode(sorted(d['counts']))).hexdigest(),six_profile_certificate=profiles.certificate);checkpoint(dict(stage='COMMON_FRESH_LAWS_READY',model=v,fold=f,record=certificates[v][str(f)]))
        for observed in base.VIEWS:
            name=v+'__'+observed;cell=score(frames[observed],rows[observed],engines,audit,budget,lambda r:checkpoint(r|dict(cell=name)));assert cell['support']['lines']==679 and cell['support']['groups']==43 and cell['support']['context_only_unmatched_lines']=={'ZL_EVA':3,'IT_EVA':896}[observed]
            if not owned:assert (cell['support']['tailwords'],cell['support']['opportunities'])=={'ZL_EVA':(4968,4289),'IT_EVA':(5023,4344)}[observed]
            cells[name]=cell
    first=next(iter(cells.values()))['bootstrap'];assert all(d['bootstrap']['groups']==first['groups'] and d['bootstrap']['indices']==first['indices'] for d in cells.values())
    for obs in base.VIEWS:
        a,b=[cells[v+'__'+obs] for v in base.VIEWS];assert observation_identity(a)==observation_identity(b) and a['contexts']==b['contexts']
    return dict(outcome=decision(cells),cells=cells,alignment=alignment,class_provenance=labels,common_fit_certificates=certificates,availability_can_change_events_across_fits=True,unmatched_rows_context_only_not_fit_or_query=True,canonical_gates_same_source_per_phase=True)

def owned_canonical():
    frames,metadata,split,folds=common.fixture();bank=('aqy','qay','abn','by');commonkeys=set((r['page'],r['locus']) for r in frames[base.VIEWS[0]])&set((r['page'],r['locus']) for r in frames[base.VIEWS[1]])
    for vi,v in enumerate(base.VIEWS):
        for i,r in enumerate(frames[v]):
            tail=[bank[(i+j)%len(bank)] for j in range(r['K']-1)];r['source_index']=2*r['source_index']+2;r['line']='o '+' '.join(tail);r['glyphs']=1+sum(map(len,tail))
        first=next(r for r in frames[v] if r['locus']=='ownedg0r.common0');first.update(line='o aqy any qny by',K=5,glyphs=1+3+3+3+2)
        context=next(r for r in frames[v] if r['group']=='ownedg0' and (r['page'],r['locus']) not in commonkeys);context.update(source_index=0,line='o qny by',K=3,glyphs=1+3+2)
        if vi:
            training=next(r for r in frames[v] if r['locus']=='ownedg1r.common1');ws=training['line'].split(' ');ws[1]='any';training['line']=' '.join(ws);training['glyphs']=sum(map(len,ws))
    barriers={}
    for v in base.VIEWS:
        barriers[v]={}
        for f,old in metadata['views'][v]['fits'].items():
            members=old['fitting_groups'];counts=Counter(w for r in frames[v] if r['fold']!=int(f) for w in r['line'].split(' ')[1:]);classes={z:Counter(w for r in frames[v] if r['group'] in gs for w in r['line'].split(' ')[1:]) for z,gs in members.items()};barriers[v][f]={k:old[k] for k in ('prior_exact','fitting_groups')}|dict(count_digest=sha256(encode(counts)).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in classes.items()})
    rows,alignment=common.match(frames,False);teachers={v:common.source_labels(frames[v],barriers[v],folds) for v in base.VIEWS};gs={r['group'] for r in rows[base.VIEWS[0]]};labels={g:teachers[base.VIEWS[0]][g] if teachers[base.VIEWS[0]][g]==teachers[base.VIEWS[1]][g] else None for g in gs};provenance={g:dict(source_labels={v:teachers[v][g] for v in base.VIEWS},common_label=labels[g]) for g in gs};fits={}
    for v in base.VIEWS:
        fits[v]={}
        for f in range(5):
            d=common.snapshot(rows[v],labels,f,False);models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),False) for z in ('A','B')};q=science.old.MixtureLaw(list(models.values()),d['prior'],False);norm=common.lexical.Lexical(q,d['classes'],False).certificate;profiles=core.six.Profiles(models,d['prior'],d['classes'],norm['unseen_gate'],False,lambda:None);fits[v][str(f)]=d['record']|dict(new_lexical_normalization=norm,six_profile_certificate=profiles.certificate)
    return frames,dict(alignment=alignment,original_fit_barriers=barriers,class_provenance=provenance,new_fit_records=fits),split,folds

def qualify(record_dir):
    frames,canonical,split,folds=owned_canonical();outputs=[];receipts=[]
    for audit in (False,True):
        start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<90,'OWNED_ORCHESTRATION_TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'OWNED_ORCHESTRATION_MEMORY_CAP'
        result=evaluate(frames,canonical,split,folds,audit,budget,lambda r:None,owned=True);result=json.loads(encode(result));assert len(encode(result))<32*1024**2;budget();outputs.append(result);receipts.append(dict(auditor=audit,seconds=time.monotonic()-start,peak_working_set_bytes=peak,result_bytes=len(encode(result)),small_vocabulary_orchestration_only_not_new_cost_gate=True))
        first=[next(r for r in result['cells'][model+'__ZL_EVA']['rows'] if r['locus']=='ownedg0r.common0') for model in base.VIEWS];assert first[0]['targets'][0]['event']==1 and first[1]['targets'][0]['event']==0;assert all(r['targets'][1]['one_substitution_from_earlier_line'] and not r['targets'][1]['unseen_to_page'] and r['targets'][1]['event']==0 for r in first)
        ph='auditor' if audit else 'producer';base.write(record_dir+'/'+ph+'.json.gz',result,True);base.write(record_dir+'/'+ph+'_complete.json',receipts[-1])
    maximum=science.compare(*outputs)
    for kind in ('digest','gate','provenance','alignment','role'):
        ff=copy.deepcopy(frames);cc=copy.deepcopy(canonical)
        if kind=='digest':cc['new_fit_records'][base.VIEWS[0]]['0']['count_digest']='wrong'
        elif kind=='gate':cc['new_fit_records'][base.VIEWS[0]]['0']['new_lexical_normalization']['unseen_gate']=2.
        elif kind=='provenance':cc['class_provenance']['ownedg42']['common_label']='A'
        elif kind=='alignment':cc['alignment']['summary']['shared_loci']=678
        else:ff[base.VIEWS[0]][0]['analysis_role']='val'
        try:prepare(ff,cc,split,folds,False,True)
        except AssertionError:pass
        else:raise AssertionError('refusal '+kind)
    for means,lows,label in (([3]*4,[2.5]*4,'MATCHED_AVAILABILITY_FOUR_CELL_ROBUST_INNOVATION_OBSTRUCTION'),([3]*4,[1,2.5,2.5,2.5],'MATCHED_AVAILABILITY_COHORT_OBSTRUCTION'),([1,3,3,3],[0,2.5,2.5,2.5],'MATCHED_AVAILABILITY_UNRESOLVED')):
        cells={str(i):dict(bootstrap=dict(summary=dict(mean_bound_fraction=str(m),low_bound_fraction=str(l)))) for i,(m,l) in enumerate(zip(means,lows,strict=True))};assert decision(cells)==label
    return dict(status='PASS',source_payload_reads=0,fullsize_small_vocabulary_receipts=receipts,maximum_audit_delta=maximum,core_math_cost_inherited_E1554=True,unmatched_before_query_context=True,fit_dependent_event_counts_preserved=True,query_and_history_identity_across_fits=True,all_four_decisions_paired_indices_JSON=True,source_role_gate_count_label_refusals=True)

def main():
    if '--owned' in sys.argv:
        tag=str(time.time_ns());path=OUT+'/qualification/'+tag;base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1555.py')))
        try:r=qualify(path);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    audit='--audit' in sys.argv;reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1555.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    phase='auditor' if audit else 'producer';start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<600,'TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'MEMORY_CAP'
    try:
        data=[]
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            for path,h in SOURCES.items():
                budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();d=json.loads(archive.read_once(path,h,cap=64*1024**2));data.append({k:d[k] for k in ('alignment','class_provenance','original_fit_barriers','new_fit_records')} if path==CANONICAL else d)
            def checkpoint(d):progress.write(encode(d).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(base.VIEWS,data[:2],strict=True)),data[2],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));assert len(encode(result))<32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';pr=base.load(OUT+'/producer_complete.json');assert pr['freeze_commit']==freeze and pr['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{phase}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise

if __name__=='__main__':main()
