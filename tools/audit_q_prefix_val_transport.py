"""Proposed E1111 audit; refuses without the same explicit scope-bound approval."""
import gzip,hashlib,json,sys,time
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.corpus.page_scoped_json import selected_json
from src.corpus.atomic_units import UnitMap
from tools.audit_E1109 import independent_measure,compare

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    start=time.monotonic();preparation=load('data/metadata/q_prefix_transport_preparation.json')
    authorization_path=ROOT/'data/metadata/q_prefix_transport_human_approval.json'
    approval=load(authorization_path) if authorization_path.exists() else None
    freeze_path='data/metadata/q_prefix_transport_code_freeze.json'
    # Independent approval checks, before any protected cache open/hash here.
    if (not approval or approval.get('status')!='APPROVED_BY_HUMAN' or
        approval.get('protocol_sha256')!=preparation['bindings']['experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md'] or
        approval.get('code_freeze_sha256')!=sha(freeze_path) or approval.get('groups')!=preparation['groups'] or
        approval.get('pages')!=preparation['pages'] or not approval.get('human_instruction','').strip()):
        raise PermissionError('Protected transport audit lacks exact explicit approval')
    out=ROOT/'results/E1111/v1/audit.json';assert not out.exists()
    frozen=load(freeze_path)
    assert frozen['preparation_sha256']==sha('data/metadata/q_prefix_transport_preparation.json')
    for bindings in (preparation['bindings'],frozen['bindings']):
        for path,h in bindings.items():
            assert sha(path)==h,path
    registration=load('data/metadata/E1111_preregistration.json')
    assert registration['approval_sha256']==sha(authorization_path)
    split=load('data/metadata/folio_split.json');old=load('data/metadata/E127_preregistration.json')
    keys=('interior_r','interior_m','last_r','last_m')
    readiness=load('results/E1111/v1/readiness.json')
    complete=load('results/E1111/v1/complete.json')
    supported=complete['outcome']!='UNASSESSABLE_SUPPORT'
    summary=load('results/E1111/v1/summary.json') if supported else None
    with gzip.open(ROOT/'results/E1111/v1/admission.json.gz','rt',encoding='utf-8') as handle:
        admission=json.load(handle)
    exact=[];details=[];total=0
    for witness in ('ZL','IT'):
        mapper=UnitMap.read(ROOT/'data/raw/E008_sources'/('STA-Eva_def.bit' if witness=='ZL' else 'STA-EvaT_def.bit'))
        eligible=[];eligibility=[];skipped={};seen=set()
        with gzip.open(ROOT/'results/E128/v1'/witness/'selected_loci.jsonl.gz','rt',encoding='utf-8') as handle:
            for source_index,page,row in selected_json(handle,set(preparation['pages']),authorized=True):
                if row is None:
                    skipped[page]=skipped.get(page,0)+1
                    continue
                group=row['folio_group']
                assert row['split']==split[group]['split']=='validation' and group in preparation['groups']
                assert page in split[group]['pages'] and row['source_id']==witness
                assert row['source_sha256']==old['inputs']['data/raw/transcriptions/'+('ZL3b-n.txt' if witness=='ZL' else 'IT2a-n.txt')]
                assert row['locus_id'] not in seen;seen.add(row['locus_id'])
                reasons=list(row['line_analysis_exclusions']);ready=not reasons
                eligibility.append(dict(source_index=source_index,locus=row['locus_id'],page=page,group=group,
                    split='validation',eligible=ready,reasons=reasons))
                if not ready:
                    continue
                tokens=list(row['strict_tokens']);assert len(tokens)>=3
                units=[mapper.encode(t)[0] for t in tokens]
                assert all(mapper.decode(u)==t for t,u in zip(tokens,units))
                eligible.append((source_index,row,tokens,units))
        assert admission[witness]==dict(eligibility=eligibility,prefix_skipped_pages=skipped)
        eligible.sort(key=lambda r:r[1]['locus_id'])
        for rep in ('EVA','STA'):
            config=witness+'_'+rep;q,y=('q','y') if rep=='EVA' else ('D1','A2')
            counts=defaultdict(lambda:[0,0,0,0]);groups={};ledger=[]
            for source_index,row,tokens,units in eligible:
                words=tokens if rep=='EVA' else units
                for i in range(1,len(words)):
                    prefixed=words[i][0]==q;base=list(words[i][1:] if prefixed else words[i])
                    is_y=words[i-1][-1]==y
                    role='SECOND' if i==1 else ('LAST' if i+1==len(words) else 'INTERIOR')
                    ledger.append(dict(source_index=source_index,locus=row['locus_id'],index=i,page=row['page'],group=row['folio_group'],
                        base=base,role=role,q=prefixed,y=is_y,excluded=not base,analysis_role='validation'))
                    if not base:
                        continue
                    assert base[-1]==words[i][-1]
                    context=row['page'],tuple(base),role
                    groups[context]=row['folio_group'];counts[context][int(is_y)*2+int(prefixed)]+=1
            with gzip.open(ROOT/'results/E1111/v1'/config/'occurrences.jsonl.gz','rt',encoding='utf-8') as handle:
                assert [json.loads(line) for line in handle]==ledger
            rebuilt=[];variablegroups=Counter()
            for context,c in sorted(counts.items()):
                n=sum(c);ys=c[2]+c[3];qs=c[1]+c[3]
                variable=min(ys,qs)>max(0,qs-(n-ys))
                rebuilt.append(dict(context=[context[0],list(context[1]),context[2]],group=groups[context],counts=dict(zip(keys,c)),n=n,variable=variable))
                if variable:
                    variablegroups[groups[context]]+=n
            with gzip.open(ROOT/'results/E1111/v1'/config/'strata.json.gz','rt',encoding='utf-8') as handle:
                assert json.load(handle)==rebuilt
            ready=dict(configuration=config,total_strata=len(rebuilt),total_occurrences=sum(sum(c) for c in counts.values()),
                variable_strata=sum(s['variable'] for s in rebuilt),variable_occurrences=sum(variablegroups.values()),
                variable_groups=len(variablegroups),variable_group_counts=dict(sorted(variablegroups.items())),
                ready=sum(variablegroups.values())>=50 and sum(s['variable'] for s in rebuilt)>=10 and len(variablegroups)>=5)
            assert ready==next(r for r in readiness if r['configuration']==config)
            if supported:
                original=next(s for s in summary['configurations'] if s['configuration']==config)
                assert original['readiness']==ready
                oracle=independent_measure(list(counts.values()));compare(original,oracle)
                for group,record in original['by_group'].items():
                    compare(record,independent_measure([c for context,c in counts.items() if groups[context]==group]))
                exact.append(oracle)
            details.append(dict(configuration=config,eligible_lines=len(eligible),occurrences=len(ledger),
                                variable_occurrences=ready['variable_occurrences'],ready=ready['ready']))
            total+=len(ledger)
            assert time.monotonic()-start<preparation['phase_seconds']
    if not supported:
        assert not all(r['ready'] for r in readiness) and not (ROOT/'results/E1111/v1/summary.json').exists()
    else:
        assert all(r['ready'] for r in readiness)
        tails=[r['upper_tail'] for r in exact];indices=sorted(range(4),key=lambda i:tails[i]);adjusted=[F(0)]*4;running=F(0)
        for pos,i in enumerate(indices):
            running=max(running,min(F(1),(4-pos)*tails[i]));adjusted[i]=running
        for original,p in zip(summary['configurations'],adjusted):
            assert F(original['upper_tail_holm']['exact'])==p
        positive=all(r['likelihood_ratio_or2']>1 and p<=F(1,20) for r,p in zip(exact,adjusted))
        negative=all(r['likelihood_ratio_or2']<=1 for r in exact)
        assert summary['outcome']==('CONDITIONAL_TRANSPORT_SUPPORTED' if positive else ('OR2_NOT_SUPPORTED' if negative else 'INCONCLUSIVE'))
    result=dict(passed=True,seconds=time.monotonic()-start,configurations=details,occurrences=total,
        shared_qualified_page_filter_and_unit_mapper=True,independent_feature_counts_and_recurrence=True,
        validation_roles_unchanged=True,excluded_f57_no_body_feature_parse=True,
        no_final_or_provider_test=True,utc=datetime.now(timezone.utc).isoformat(),auditor_sha256=sha('tools/audit_q_prefix_val_transport.py'))
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('E1111 audit passed; protected roles/exclusions and complete fixed endpoint verified')

if __name__=='__main__':
    main()
