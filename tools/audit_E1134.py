"""Independent full derived ordinal-frame and exact allocation-score audit."""
import sys,time,json,gzip,random
from pathlib import Path
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1134_inputs import load,gz,verify,inputs,VIEWS
from tools.E1134_ordinal_oracle import rebuild,independent_score
def main():
    start=time.monotonic();reg=load('data/metadata/E1134_preregistration.json')
    for p in ('data/metadata/E1134_preregistration.json','data/metadata/E1134_code_freeze.json','results/E1134/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];frames={};readiness=[];pairs=slots=0;summary=load('results/E1134/v1/summary.json')
    for view in VIEWS:
        f=rebuild(*inputs(view));assert f==gz(f'results/E1134/v1/{view}/frame.json.gz');frames[view]=f;readiness.append(dict(configuration=view,**f['readiness']));pairs+=len(f['pairs']);slots+=len(f['slots'])
    assert readiness==load('results/E1134/v1/readiness.json');checked=0;decisions=[];group_scores=0
    if not all(r['ready'] for r in readiness):
        assert summary['outcome']=='UNASSESSABLE_SUPPORT' and summary['effect_score']=='NOT_RUN' and summary['allocations']==0
        for view in VIEWS:assert not (R/f'results/E1134/v1/{view}/observed.json').exists() and not (R/f'results/E1134/v1/{view}/allocations.jsonl.gz').exists()
    else:
        for vi,view in enumerate(VIEWS):
            f=frames[view];folder=f'results/E1134/v1/{view}';obs=independent_score(f,list(range(len(f['slots']))));assert obs==load(f'{folder}/observed.json');rng=random.Random(1134000+vi);nulls=[]
            with gzip.open(R/f'{folder}/allocations.jsonl.gz','rt',encoding='utf-8') as stream:
                for draw,line in enumerate(stream):
                    record=json.loads(line);assert draw==record['draw'];ids=list(range(len(f['slots'])))
                    for pool in f['pools']:
                        donors=pool['slots'].copy();rng.shuffle(donors)
                        for dest,source in zip(pool['slots'],donors):ids[dest]=source
                    assert record['donor_indices']==ids and sorted(ids)==list(range(len(ids)))
                    for dest,source in enumerate(ids):
                        for k in ('locus_id','length','role'):assert f['slots'][dest][k]==f['slots'][source][k]
                    z=independent_score(f,ids);assert z==record['score'];nulls.append(F(z['rate']));checked+=1;group_scores+=len(z['group_matches'])
                    if checked%100==0:assert time.monotonic()<deadline,'900secondauditcap'
            assert len(nulls)==999;gs=f['groups'];expected=sum((F(g['expected_matches'])/g['pairs'] for g in gs),F(0))/len(gs);observed=F(obs['rate']);residual=observed-expected;deletions=[]
            for g in gs:
                contribution=F(obs['group_matches'][g['group']],g['pairs'])-F(g['expected_matches'])/g['pairs'];v=(residual*len(gs)-contribution)/(len(gs)-1);deletions.append(dict(omitted=g['group'],residual=str(v)))
            extreme=sum(v>=observed for v in nulls);tail=F(extreme+1,1000);passed=residual>=F(1,200) and tail<=F(1,100) and min(F(d['residual']) for d in deletions)>0
            result=dict(observed_rate=str(observed),expected_rate=str(expected),residual=str(residual),extreme=extreme,upper_tail=str(tail),null_mean=str(sum(nulls,F(0))/999),null_min=str(min(nulls)),null_max=str(max(nulls)),deletions=deletions,passed=passed,configuration=view);assert result==load(f'{folder}/summary.json');decisions.append(passed);print('audit',view,'all999',round(time.monotonic()-start,2),flush=True)
        expected='CROSSLINE_ORDINAL_CONSTRAINT' if all(decisions) else 'ORDINAL_CRITERION_NOT_MET';assert expected==summary['outcome']
    result=dict(audit='PASS',outcome=summary['outcome'],seconds=time.monotonic()-start,source_slots=slots,aligned_pairs=pairs,complete_allocations=checked,group_integer_scores=group_scores,independent_donor_pair_expectations=True,no_production_frame_score_interpret_imports=True,raw_source_audit_reused_not_reopened=True)
    with (R/'results/E1134/audit.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
