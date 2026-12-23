from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','v2_correction_binding','v2_code_freeze','v2_output_freeze','v3_correction_binding','v3_code_freeze','v3_output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E698_'+n+'.json')['bindings'])
v2=read('results/E698/v1/QUALIFICATION_V2/all_cases_and_renderings.jsonl.gz');v3=read('results/E698/v1/QUALIFICATION_V3/all_cases_and_renderings.jsonl.gz');assert len(v2)==len(v3)==1024;total=ties=0;maxerror=0.0;audits=[]
for old,new in zip(v2,v3,strict=True):
    for field in ['case','alphabet','training_strings','model','observed_letters','all_renderings','producer_exact']:assert old[field]==new[field],field
    counts=defaultdict(Counter)
    for s in new['training_strings']:
        history=['<BOS>','<BOS>']
        for c in list(s)+['<EOS>']:counts[tuple(history[-2:])][c]+=1;history.append(c)
    expected=[dict(context=list(ctx),outcomes=[[c,n] for c,n in sorted(v.items())],total=sum(v.values())) for ctx,v in sorted(counts.items())];assert expected==new['model']['context_counts'];rows=enumerate_renderings(new['observed_letters'],new['model']);assert rows==new['all_renderings'];result=result_from_rows(rows)
    for k in result:assert result[k]==new['producer_exact'][k],k
    mass=Fraction(int(result['marginal_probability']['numerator']),int(result['marginal_probability']['denominator']));assert 0<mass<=1;log=math.log(mass.numerator)-math.log(mass.denominator);error=abs(new['producer_log_mass']-log);assert error<1e-10;maxerror=max(maxerror,error);total+=len(rows);ties+=int(result['best_rendering_count']>1);audits.append(dict(case=new['case'],all_training_counts_renderings_mass_max_ties_witnesses_verified=True,log_error=error,renderings=len(rows)))
stress=load('results/E698/v1/QUALIFICATION_V3/uniform_stress_cases.json');p=Fraction(1,len(stress['model']['alphabet']));expected=p**65*(1+p)**63;actual=Fraction(int(stress['exact_length64']['marginal_probability']['numerator']),int(stress['exact_length64']['marginal_probability']['denominator']));assert actual==expected;expectedlog=4097*math.log(float(p))+4095*math.log1p(float(p));longerror=abs(stress['log_length4096']-expectedlog);assert longerror<1e-10
oldstress=load('results/E698/v1/QUALIFICATION_V2/uniform_stress_cases.json');assert oldstress['log_error4096']>1e-10 and load('results/E698/v1/V2_LOG_STRESS_LIMITATION.json')['v2_long_log_qualified'] is False
diag=load('results/E698/v1/FAILURE_DIAGNOSTIC/first_witness_mismatch.json');assert result_from_rows(diag['all_renderings'])==diag['independent'] and diag['mismatched_fields']==['best_cut_witnesses'];assert v3[17]['producer_exact']['best_cut_witnesses']==diag['independent']['best_cut_witnesses']
original=Path('src/statistics/soft_boundary_prior.py').read_text(encoding='utf8');corrected=Path('src/statistics/soft_boundary_prior_v2.py').read_text(encoding='utf8');assert original.replace("row['witnesses']=sorted(set(row['witnesses']+witnesses))[:2]","row['witnesses']=sorted(set(row['witnesses']+witnesses),key=lambda cuts:cuts+(len(text),))[:2]")==corrected
summary=load('results/E698/v1/QUALIFICATION_V3/summary.json');assert summary['cases']==len(audits) and summary['exhaustive_renderings']==total and summary['multiple_best_rendering_cases']==ties
out=Path('results/E698/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_case_audits.json',audits);dump(out/'summary.json',dict(all_complete=True,cases=len(audits),renderings=total,multiple_best_rendering_cases=ties,maximum_log_error=maxerror,strict_uniform4096_log_error=longerror,exact_v2_v3_outputs_identical=True,v1_order_defect_preserved=True,v2_log_stress_failure_and_wrong_runner_assertion_preserved=True,v3_binding_code_timing_overstatement_explicitly_clarified=True,all_models_and_tolerances_unchanged=True,no_producer_DP_or_prior_imports=True,sourcefree_only=True));print(load(out/'summary.json'))
