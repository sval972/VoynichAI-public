"""Exact all-recorded-whole-line choice transport; no synthetic transcription."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import io,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1564 as transport,E1515 as bounds
from tools.E1519_cost import working_set
base,archive,encode,scope=transport.base,transport.archive,transport.encode,transport.scope
GRANT=transport.GRANT;OUT='results/E1565';REG='data/metadata/E1565_registration.json';AUTH='data/metadata/E1565_standing_authority_application.json';PROTOCOL='experiments/E1565_WITNESS_CHOICE_VAL_PROTOCOL.md'


def project(parsed,grant,v,audit,budget):
    view=transport.prepare(parsed,grant,audit);flags=view['flags'];out={}
    for row in view['rows']:
        budget();assert row['locus'] not in out;ps=transport.core.parts(row['states'],flags,audit);expectation=transport.core.expected(row,flags,audit);d=F(ps[2])-expectation[2];assert d==F(ps[0])-expectation[0] and F(ps[1])==expectation[1]
        out[row['locus']]={k:row[k] for k in ('source_index','locus','page','group','tail_digest','original_derived_start','original_derived_end_exclusive')}|dict(witness=v,original_ledger_sha256=grant['sources'][scope.val_path(v)],tail_words=len(row['states']),junctions=len(row['states'])-1,observed_adjacent=ps[0],observed_chord=ps[1],observed_closed=ps[2],expected_exact=list(map(str,expectation)),delta_exact=str(d))
    return out


def align(indexes):
    left,right=base.VIEWS;common=set(indexes[left])&set(indexes[right]);paired=[]
    for locus in sorted(common):
        options=[indexes[v][locus] for v in base.VIEWS];assert all(options[0][k]==options[1][k] for k in ('locus','page','group'))
        paired.append(dict(locus=locus,page=options[0]['page'],group=options[0]['group'],options=options))
    unmatched={v:[r|dict(reason='MISSING_OTHER_ELIGIBLE_LOCUS') for locus,r in sorted(xs.items()) if locus not in common] for v,xs in indexes.items()};groups={r['group'] for r in paired}
    support=dict(paired_loci=len(paired),groups=len(groups),original_lines={v:len(xs) for v,xs in indexes.items()},matched_tail_words={v:sum(r['options'][i]['tail_words'] for r in paired) for i,v in enumerate(base.VIEWS)},unmatched_lines={v:len(xs) for v,xs in unmatched.items()},passes=len(paired)>=300 and len(groups)>=15)
    return dict(paired=paired,unmatched=unmatched,support=support)


def analyze(data,audit,budget,checkpoint):
    if not data['support']['passes']:return data|dict(outcome='UNASSESSABLE_TRANSPORT_ALIGNMENT_SUPPORT')
    result,work=bounds.analyze(data,audit,budget,checkpoint)
    for w in work:checkpoint(dict(optimizer_work=w))
    result['outcome']='TRANSPORTED_17GROUP_'+result['outcome'];return result


def evaluate(read,grant,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');parser=scope.transport.oracle.project if audit else scope.transport.production.project;indexes={}
    for v in base.VIEWS:
        parsed=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET);assert (len(parsed),sum(r['K']-1 for r in parsed),sum(r['observed_glyphs'] for r in parsed))==transport.EXPECTED[v];indexes[v]=project(parsed,grant,v,audit,budget);checkpoint(dict(view=v,original_lines=len(parsed)))
    data=align(indexes);checkpoint(dict(support=data['support']));result=analyze(data,audit,budget,checkpoint);result.update(exposure='PREVIOUSLY_EVALUATED_VAL_WITH_KNOWN_AGGREGATE_RESIDUAL',not_an_exported_or_merged_transcription=True,group_support_adaptation_before_payload=True);return result


def qualify():
    grant=base.load(GRANT);reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1));auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True);scope.check_scope(reg,grant,auth)
    for changed in (reg|dict(groups=grant['groups']+['f57']),reg|dict(passes_per_file=dict(producer=2,auditor=1))):
        try:scope.check_scope(changed,grant,auth)
        except AssertionError:pass
        else:raise AssertionError('scope expansion')
    toygrant=dict(groups=['owned'],sources={scope.val_path(v):'0'*64 for v in base.VIEWS});outputs=[]
    def row(i,tail):return dict(source_index=i,locus=f'f8r.{i+1}',page='f8r',group='owned',tail=tail,K=len(tail.split())+1,original_derived_start=10*i,original_derived_end_exclusive=10*i+len(tail.split()))
    for audit in (False,True):
        indexes={v:project([row(0,'aa ay qy aa' if i==0 else 'aa ay qy qy aa')]+([row(1,'aa ay')] if i==0 else []),toygrant,v,audit,lambda:None) for i,v in enumerate(base.VIEWS)};data=align(indexes);assert data['support']['paired_loci']==1 and data['support']['unmatched_lines']==dict(ZL_EVA=1,IT_EVA=0) and not data['support']['passes'];assert analyze(data,audit,lambda:None,lambda r:None)['outcome']=='UNASSESSABLE_TRANSPORT_ALIGNMENT_SUPPORT'
        bad=json.loads(encode(indexes));bad[base.VIEWS[1]]['f8r.1']['page']='f8v'
        try:align(bad)
        except AssertionError:pass
        else:raise AssertionError('conflicting identity')
        data['support']['passes']=True;result=analyze(data,audit,lambda:None,lambda r:None);assert result['floor']<=result['ceiling'];assert result['paired'][0]['options'][0]['junctions']!=result['paired'][0]['options'][1]['junctions'];assert result['paired'][0]['options'][0]['original_derived_start']==0;outputs.append(json.loads(encode(result)))
    maximum=transport.train.prior.strict_compare(*outputs)
    return dict(status='PASS',source_payload_reads=0,exact_projection_and_original_indices=True,conflicting_alignment_refused=True,missing_not_zero=True,varying_denominators_and_independent_optimizers=True,full_owned_wrapper_JSON_replay=True,standing_scope_expansion_refused=True,inherited_E1564_identity_first_parsers=True,maximum_owned_delta=maximum)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1565.py')))
        try:t=time.monotonic();r=qualify()|dict(seconds=time.monotonic()-t);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    reg=base.load(REG);auth=base.load(AUTH);grant=base.load(GRANT);scope.check_scope(reg,grant,auth);assert auth['registration_sha256']==base.sha(REG) and auth['standing_grant_sha256']==base.sha(GRANT) and auth['question_item_id']==grant['question_item_id'] and auth['code_sha256']==base.sha('tools/E1565.py');assert all(base.sha(p)==h for p,h in reg['bindings'].items()) and base.load(reg['qualification'])['status']=='PASS'
    audit='--audit' in sys.argv;ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1565.py','tools/E1515_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=grant['sources']));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<60,'TIME_CAP';peak=max(peak,working_set());assert peak<256*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in grant['sources'] and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=grant['sources'][path]))+'\n');journal.flush();return archive.read_once(path,grant['sources'][path],cap=64*1024**2)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=json.loads(encode(evaluate(read,grant,audit,budget,checkpoint)))
        assert set(consumed)==set(grant['sources']);budget();maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=train.prior.strict_compare(result,base.readgz(p))
        assert len(encode(result))<=32*1024**2;p=OUT+f'/{ph}.json.gz';base.write(p,result,True);r=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',r);print(json.dumps(r))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main()
