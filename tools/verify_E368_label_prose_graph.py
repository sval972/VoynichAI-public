"""Independent incidence/group/rank arithmetic on the immutable TRAIN ledger."""
from pathlib import Path
import sys,json,gzip,hashlib,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.research_checkpoint_helpers import check_guard
root=Path.cwd();start=time.perf_counter()
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def gz(p):
    with gzip.open(root/p,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]
def sha(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E368_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E368_label_prose_graph_producer_v1');assert read('results/E368/v1/fixtures.json')==dict(tests=13,failures=0,errors=0)
rows=gz(reg['TRAIN_ledger']);split=read('data/metadata/folio_split.json');index={}
def view(r):
    assert r['split']=='train' and split[r['folio_group']]['split']=='train'
    reasons=set(r['flags'])
    if r['strict_tokens'] is None or len(r['strict_tokens'])==0:reasons.add('no_plain_strict_tokens')
    if r['invalid_locus']:reasons.add('invalid_locus')
    if set(r['boundaries'])-{'certain'}:reasons.add('uncertain_boundary')
    role={'L0':'LABEL','L1':'LABEL','Lz':'LABEL','P0':'PROSE','P1':'PROSE'}.get(r['locus_type'],'OTHER')
    return dict(role=role,qualified=len(reasons)==0,reasons=sorted(reasons))
for r in rows:
    assert r['source_id'] in ('ZL','IT');d=index.setdefault(r['locus_id'],{});assert r['source_id'] not in d;d[r['source_id']]=r
pairs=[]
for locus,d in sorted(index.items()):
    a=d.get('ZL');b=d.get('IT');qa=None if a is None else view(a);qb=None if b is None else view(b);reasons=[]
    if a is None or b is None:reasons=['missing_witness'];ok=False
    else:
        assert a['folio_group']==b['folio_group']
        if not (qa['qualified'] and qb['qualified']):reasons.append('unqualified_witness')
        if a['text_without_comments']!=b['text_without_comments']:reasons.append('whole_locus_literal_disagreement')
        if a['locus_type']!=b['locus_type']:reasons.append('locus_type_disagreement')
        ok=not reasons
    pairs.append(dict(locus_id=locus,corroborated=ok,reasons=reasons,ZL=None if a is None else dict(row=a,assessment=qa),IT=None if b is None else dict(row=b,assessment=qb)))
assert pairs==gz('results/E368/v1/all_paired_locus_ledger.jsonl.gz')
cohorts={s:[r for r in rows if r['source_id']==s] for s in ('ZL','IT')};cohorts['PAIR']=[p['ZL']['row'] for p in pairs if p['corroborated']];graphs={};cohort_summaries={}
eligible={r['group']:r['eligible_train'] for r in read('results/E329/v1/group_eligibility.json')}
for s,rs in cohorts.items():
    by={}
    for r in rs:
        v=view(r)
        if not v['qualified'] or v['role']=='OTHER':continue
        for i,t in enumerate(r['strict_tokens']):
            by.setdefault(t,[]).append(dict(source_id=s,token=t,locus_id=r['locus_id'],token_index=i,role=v['role'],locus_type=r['locus_type'],locator=r['locator'],page=r['page'],physical_group=r['folio_group'],complete_single_label=v['role']=='LABEL' and len(r['strict_tokens'])==1))
    expected=[]
    for t,es in sorted(by.items()):
        groups={role:sorted(set(e['physical_group'] for e in es if e['role']==role)) for role in ('LABEL','PROSE')};counts=collections.Counter(e['role'] for e in es);allgroups=sorted(set(groups['LABEL'])|set(groups['PROSE']))
        expected.append(dict(token=t,label_occurrences=counts['LABEL'],prose_occurrences=counts['PROSE'],label_groups=groups['LABEL'],prose_groups=groups['PROSE'],total_groups=allgroups,complete_single_label_occurrences=sum(e['complete_single_label'] for e in es),cross_role=counts['LABEL']>0 and counts['PROSE']>0,candidate=len(groups['LABEL'])>=2 and len(groups['PROSE'])>=2 and len(allgroups)>=3,incidence=es))
    assert expected==gz('results/E368/v1/'+s+'_all_surface_nodes.jsonl.gz');graphs[s]=expected
    ranked=sorted([n for n in expected if n['candidate']],key=lambda n:(-min(len(n['label_groups']),len(n['prose_groups'])),-len(n['total_groups']),len(n['token']),n['token']))
    er=[dict(rank=i+1,**{k:v for k,v in n.items() if k!='incidence'},E329_eligible_groups=[g for g in n['total_groups'] if eligible.get(g,False)]) for i,n in enumerate(ranked)];assert er==read('results/E368/v1/'+s+'_candidate_rank.json')
    cohort_summaries[s]=dict(all_types=len(expected),label_types=sum(n['label_occurrences']>0 for n in expected),prose_types=sum(n['prose_occurrences']>0 for n in expected),cross_role_types=sum(n['cross_role'] for n in expected),candidate_types=len(ranked),candidate_complete_single_label_types=sum(n['complete_single_label_occurrences']>0 for n in ranked),role_occurrences={role:sum(n[role.lower()+'_occurrences'] for n in expected) for role in ('LABEL','PROSE')})
sources={}
for s in ('ZL','IT'):
    rs=cohorts[s];qs=[r for r in rs if view(r)['qualified']];sources[s]=dict(source_rows=len(rs),all_locus_types=dict(sorted(collections.Counter(r['locus_type'] for r in rs).items())),qualified_locus_types=dict(sorted(collections.Counter(r['locus_type'] for r in qs).items())),qualified_role_loci={role:sum(view(r)['role']==role for r in qs) for role in ('LABEL','PROSE','OTHER')})
res=dict(sources=sources,paired_loci=len(pairs),corroborated_loci=sum(p['corroborated'] for p in pairs),paired_failure_reasons=dict(sorted(collections.Counter(reason for p in pairs for reason in p['reasons']).items())),cohorts=cohort_summaries,no_semantic_or_phonetic_assignment=True,no_independent_transcription_claim=True);assert res==read('results/E368/v1/summary.json')
pred=dict(G1='PASS',G2='PASS' if res['cohorts']['PAIR']['candidate_types']>=10 else 'FAIL',G3='PASS' if res['cohorts']['PAIR']['candidate_complete_single_label_types']>=5 else 'FAIL');old=read('results/E368/v1/predictions.json');assert old['G1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='G1')
elapsed=time.perf_counter()-start;assert elapsed<=reg['math_seconds_cap']
v=dict(status='pass',selected_rows=len(rows),paired_loci=len(pairs),all_graph_nodes=sum(len(ns) for ns in graphs.values()),all_incidence_entries=sum(len(n['incidence']) for ns in graphs.values() for n in ns),final_predictions=pred,seconds=elapsed,no_production_graph_import=True,shared_audited_TRAIN_ledger_provenance_disclosed=True,all_sources_unchanged=True,no_independent_transcription_or_semantics=True)
(root/'results/E368/v1/independent_validation.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');print(v)
