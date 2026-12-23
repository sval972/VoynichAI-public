"""Qualify or, only after explicit scope-bound approval, execute proposed E1111."""
import argparse,gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.corpus.page_scoped_json import selected_json
from src.corpus.atomic_units import UnitMap
from src.statistics.spacing import apply_policy
from src.statistics.q_prefix_validation import require_authorization,collect_validation
from src.statistics.q_prefix_conditioning import measure,support,holm,rational

PREPARATION='data/metadata/q_prefix_transport_preparation.json'
FREEZE='data/metadata/q_prefix_transport_code_freeze.json'
APPROVAL='data/metadata/q_prefix_transport_human_approval.json'

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def dump(path,data):
    (ROOT/path).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')

def gzjson(path,data):
    (ROOT/path).write_bytes(gzip.compress((json.dumps(data,separators=(',',':'))+'\n').encode(),mtime=0))

def check_bindings(bindings):
    for path,h in bindings.items():
        assert sha(path)==h,path

def qualify():
    preparation=load(PREPARATION)
    check_bindings(preparation['bindings']) # opaque cached byte hashes, never decompresses VAL
    suite=unittest.TestSuite()
    for pattern in ('test_q_prefix_validation.py','test_q_prefix_conditioning.py',
                    'test_conditional_layout.py','test_hypergeometric_recurrence_reference.py'):
        suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    assert result.wasSuccessful()
    assert not (ROOT/FREEZE).exists()
    paths=['src/corpus/page_scoped_json.py','src/statistics/q_prefix_validation.py',
        'src/statistics/q_prefix_conditioning.py','src/statistics/conditional_layout.py',
        'src/statistics/hypergeometric_recurrence_reference.py','tests/test_q_prefix_validation.py',
        'tests/test_q_prefix_conditioning.py','tests/test_conditional_layout.py',
        'tests/test_hypergeometric_recurrence_reference.py','tools/run_q_prefix_val_transport.py',
        'tools/audit_q_prefix_val_transport.py','tools/audit_E1109.py']
    dump(FREEZE,dict(utc=datetime.now(timezone.utc).isoformat(),preparation_sha256=sha(PREPARATION),
        bindings={p:sha(p) for p in paths},source_free_tests=result.testsRun,
        protected_body_opened=False,authorization_status='NOT_AUTHORIZED'))
    print('Qualification/freeze complete; no protected body opened; explicit approval still required')

def execute():
    start=time.monotonic();preparation=load(PREPARATION)
    # Refuse before even checking protected cache hashes if approval is absent.
    approval=load(APPROVAL) if (ROOT/APPROVAL).exists() else None
    require_authorization(preparation,sha(FREEZE),approval)
    frozen=load(FREEZE)
    assert frozen['preparation_sha256']==sha(PREPARATION)
    check_bindings(frozen['bindings']);check_bindings(preparation['bindings'])
    out=ROOT/'results/E1111/v1';out.mkdir(parents=True,exist_ok=False)
    regpath='data/metadata/E1111_preregistration.json'
    assert not (ROOT/regpath).exists()
    dump(regpath,dict(utc=datetime.now(timezone.utc).isoformat(),protocol='experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md',
        preparation_sha256=sha(PREPARATION),code_freeze_sha256=sha(FREEZE),approval_sha256=sha(APPROVAL),
        groups=preparation['groups'],pages=preparation['pages'],before_protected_source_open=True))
    dump('results/E1111/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),argv=sys.argv,
        executable=sys.executable,authorization_sha256=sha(APPROVAL),protected_roles_remain_validation=True))
    split=load('data/metadata/folio_split.json')
    old=load('data/metadata/E127_preregistration.json')
    source=[];admission={}
    for witness in ('ZL','IT'):
        path='results/E128/v1/'+witness+'/selected_loci.jsonl.gz'
        mapper=UnitMap.read(ROOT/'data/raw/E008_sources'/('STA-Eva_def.bit' if witness=='ZL' else 'STA-EvaT_def.bit'))
        eligibility=[];prefix_skips={};eligible=[];seen=set()
        with gzip.open(ROOT/path,'rt',encoding='utf-8') as handle:
            for source_index,page,row in selected_json(handle,set(preparation['pages']),authorized=True):
                if row is None:
                    prefix_skips[page]=prefix_skips.get(page,0)+1
                    continue
                group=row['folio_group']
                assert group in preparation['groups'] and split[group]['split']==row['split']=='validation'
                assert page in split[group]['pages'] and row['source_id']==witness
                assert row['source_sha256']==old['inputs']['data/raw/transcriptions/'+('ZL3b-n.txt' if witness=='ZL' else 'IT2a-n.txt')]
                assert row['locus_id'] not in seen;seen.add(row['locus_id'])
                policy=apply_policy(row,'strict-v1')
                eligibility.append(dict(source_index=source_index,locus=row['locus_id'],page=page,group=group,
                    split='validation',eligible=policy['policy_eligible'],reasons=policy['policy_exclusions']))
                if not policy['policy_eligible']:
                    continue
                tokens=policy['policy_tokens'];units=[mapper.encode(t)[0] for t in tokens]
                assert all(mapper.decode(u)==t for t,u in zip(tokens,units))
                eligible.append((source_index,dict(split='validation',tokens=tokens,units=units,page=page,
                    folio_group=group,locus_id=row['locus_id'])))
        source.append((witness,sorted(eligible,key=lambda item:item[1]['locus_id'])))
        admission[witness]=dict(eligibility=eligibility,prefix_skipped_pages=prefix_skips)
    gzjson('results/E1111/v1/admission.json.gz',admission)
    prepared=[]
    for witness,lines in source:
        for rep in ('EVA','STA'):
            config=witness+'_'+rep;folder=out/config;folder.mkdir()
            strata,ledger=collect_validation(lines,rep)
            ready=dict(configuration=config,**support(strata))
            gzjson((folder/'strata.json.gz').relative_to(ROOT),strata)
            with gzip.GzipFile(filename=str(folder/'occurrences.jsonl.gz'),mode='wb',mtime=0) as output:
                for row in ledger:
                    output.write((json.dumps(row,separators=(',',':'))+'\n').encode())
            prepared.append(dict(configuration=config,strata=strata,ready=ready))
    dump('results/E1111/v1/readiness.json',[r['ready'] for r in prepared])
    if not all(r['ready']['ready'] for r in prepared):
        dump('results/E1111/v1/complete.json',dict(complete=True,outcome='UNASSESSABLE_SUPPORT',seconds=time.monotonic()-start))
        print('Frozen transport support gate failed; no rescue or effect scoring')
        return
    summaries=[]
    for r in prepared:
        s=measure(r['strata']);s.update(configuration=r['configuration'],readiness=r['ready'],
            by_group={g:measure([t for t in r['strata'] if t['group']==g]) for g in sorted({t['group'] for t in r['strata']})})
        summaries.append(s)
        assert time.monotonic()-start<preparation['phase_seconds']
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<preparation['output_cap_bytes']
    adjusted=holm([F(s['upper_tail']['exact']) for s in summaries])
    for s,p in zip(summaries,adjusted):
        s['upper_tail_holm']=rational(p)
    positive=all(F(s['likelihood_ratio_or2']['exact'])>1 and p<=F(1,20) for s,p in zip(summaries,adjusted))
    negative=all(F(s['likelihood_ratio_or2']['exact'])<=1 for s in summaries)
    outcome='CONDITIONAL_TRANSPORT_SUPPORTED' if positive else ('OR2_NOT_SUPPORTED' if negative else 'INCONCLUSIVE')
    dump('results/E1111/v1/summary.json',dict(configurations=summaries,outcome=outcome,
        previously_used_validation_not_pristine=True,final_and_provider_test_used=False))
    dump('results/E1111/v1/exposure.json',dict(groups=preparation['groups'],pages=preparation['pages'],
        excluded_f57_before_body_json=True,roles_unchanged=True,already_E128_evaluated=True,
        unlocated_public_exposure_unresolved=True,final_and_provider_test_used=False,feature_rules_unchanged=True))
    dump('results/E1111/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start))
    print('Frozen E1111evaluation completed:',outcome,'(previously used VAL; no fresh/semantic claim)')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('qualify','execute'));args=parser.parse_args()
    qualify() if args.mode=='qualify' else execute()
