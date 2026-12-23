from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
import sys,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E703_reverse_boundary_oracle import reverse_viterbi
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E703_'+n+'.json')['bindings'])
original=read('results/E698/v1/QUALIFICATION_V3/all_cases_and_renderings.jsonl.gz');rows=read('results/E703/v1/QUALIFICATION/all_finite_viterbi_cases.jsonl.gz');assert len(rows)==len(original)==1024;fields=['maximum_rendering_probability','best_rendering_count','best_cut_witnesses','admissible_renderings','peak_forward_states'];audits=[]
for source,c in zip(original,rows,strict=True):
    assert (source['case'],source['model'],source['observed_letters'])==(c['case'],c['model'],c['observed_letters']);expected=reverse_viterbi(c['observed_letters'],c['model']);assert expected==c['independent_reverse_result']
    for field in fields:assert c['adapter_result'][field]==source['producer_exact'][field]==expected[field]
    r=c['adapter_result'];assert 'marginal_probability' not in r and r['total_marginal_not_computed'] is True and len(r['best_cut_witnesses'])==min(2,r['best_rendering_count']);audits.append(dict(case=c['case'],all_fields_and_original_parity_independently_verified=True))
stress=load('results/E703/v1/QUALIFICATION/uniform_stress_cases.json')
for s in stress:
    n=s['length'];r=s['adapter_result'];expected=Fraction(1,4)**(n+1);record=r['maximum_rendering_probability'];assert Fraction(int(record['numerator']),int(record['denominator']))==expected and r['best_rendering_count']==1 and r['best_cut_witnesses']==[[n]];assert s['independent_reverse_result']==reverse_viterbi('A'*n,s['model'])
timing=load('results/E703/v1/QUALIFICATION/fixed_synthetic_timing.json');rng=random.Random(703);alphabet=list('ABCDE');training=[' '.join(''.join(rng.choice(alphabet) for _ in range(rng.randint(1,7))) for _ in range(12)) for _ in range(200)];assert training==timing['training_strings'];counts=defaultdict(Counter)
for s in training:
    history=['<BOS>','<BOS>']
    for c in list(s)+['<EOS>']:counts[tuple(history[-2:])][c]+=1;history.append(c)
expected=[dict(context=list(ctx),outcomes=[[c,n] for c,n in sorted(v.items())],total=sum(v.values())) for ctx,v in sorted(counts.items())];assert expected==timing['model']['context_counts']
for t in timing['probes']:
    n=t['length'];text=('ABCDE'*((n+4)//5))[:n];expected=reverse_viterbi(text,timing['model']);assert expected==t['reverse']
    for field in fields:assert t['full_exact'][field]==t['adapter'][field]==expected[field]
out=Path('results/E703/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_case_audits.json',audits);dump(out/'summary.json',dict(all_complete=True,cases=len(audits),uniform_stress_cases=len(stress),nonuniform_timing_cases=len(timing['probes']),all_maxima_counts_and_witnesses_equal=True,timing_values_preserved_not_rebenchmarked=True,no_producer_prior_or_DP_imports=True,sourcefree_only=True));print(load(out/'summary.json'))
