"""Independent RAW source arithmetic and complete-density/group comparisons."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import log2
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E269_control_spec import encode
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_E269_open_historical_inverse import source_oracle
from tools.E267_control_spec import toy_training

PAIRS={'OPEN_M2':'RAW_M2','LEX90_M2_10':'RAW_LEX90_M2_10'}

def comparison(a,b):
    nll=lambda p:log2(p.denominator)-log2(p.numerator) if p else None
    status='FINITE' if a and b else 'BOTH_ZERO' if not a and not b else 'CANONICAL_ZERO' if not a else 'RAW_ZERO'
    return dict(canonical_probability=a,RAW_probability=b,canonical_nll_bits=nll(a),RAW_nll_bits=nll(b),comparison_status=status,canonical_gain_bits=nll(b)-nll(a) if a and b else None,canonical_model_posterior_equal_labels=a/(a+b) if a+b else None)

def metrics(rows,which):
    pages=defaultdict(list)
    for r in rows:pages[r['original_reference']['page_event_path']].append(r['comparison'][which+'_nll_bits'])
    return dict(records=len(rows),pages=len(pages),bits_per_surface=sum(r['comparison'][which+'_nll_bits'] for r in rows)/len(rows) if rows else None,equal_page_bits_per_surface=sum(sum(v)/len(v) for v in pages.values())/len(pages) if pages else None,page_metrics={g:dict(records=len(v),total_bits=sum(v),bits_per_surface=sum(v)/len(v)) for g,v in sorted(pages.items())})

def summary(rows):
    comparisons={}
    for label,rawlabel in PAIRS.items():
        original=[r for r in rows if r['pair']==label and r['kind']=='ORIGINAL'];common=[r for r in original if r['comparison']['comparison_status']=='FINITE'];altered=[r for r in rows if r['pair']==label and r['kind']=='ORDER_PERTURBED' and not r['identical_to_original']];index={r['target_index']:r for r in original};paired=[]
        for r in altered:
            a=index[r['target_index']]
            if a['comparison']['comparison_status']=='FINITE' and r['comparison']['comparison_status']=='FINITE':paired.append((a,r))
        comparisons[label]=dict(RAW_model=rawlabel,original_cases=len(original),canonical_original_supported=sum(F(*r['comparison']['canonical_probability'])>0 for r in original),RAW_original_supported=sum(F(*r['comparison']['RAW_probability'])>0 for r in original),canonical_full_original_loss_infinite=any(not F(*r['comparison']['canonical_probability']) for r in original),RAW_full_original_loss_infinite=any(not F(*r['comparison']['RAW_probability']) for r in original),common_original_metrics={which:metrics(common,which) for which in ('canonical','RAW')},altered_cases=len(altered),finite_paired_altered_cases=len(paired),finite_paired_target_indices=[a['target_index'] for a,b in paired],mean_original_gain_on_paired_targets=sum(a['comparison']['canonical_gain_bits'] for a,b in paired)/len(paired) if paired else None,mean_altered_gain_on_paired_targets=sum(b['comparison']['canonical_gain_bits'] for a,b in paired)/len(paired) if paired else None,all_record_status_counts={status:sum(r['comparison']['comparison_status']==status for r in rows if r['pair']==label) for status in ('FINITE','BOTH_ZERO','CANONICAL_ZERO','RAW_ZERO')})
    def beats(label):
        c=comparisons[label];a=c['common_original_metrics']['canonical'];b=c['common_original_metrics']['RAW']
        return c['original_cases']==100 and a['records']==100 and a['bits_per_surface']<b['bits_per_surface'] and a['equal_page_bits_per_surface']<b['equal_page_bits_per_surface']
    pred=dict(OPEN_beats_RAW_token_and_page_all_100=beats('OPEN_M2'),mixture_beats_RAW_mixture_token_and_page_all_100=beats('LEX90_M2_10'),canonical_gain_original_exceeds_altered_both_pairs_all_67=all(c['altered_cases']==67 and c['finite_paired_altered_cases']==67 and c['mean_original_gain_on_paired_targets']>c['mean_altered_gain_on_paired_targets'] for c in comparisons.values()))
    return dict(comparisons=comparisons,predictions=pred,joint_descriptive_pass=all(pred.values()),comparison_records=len(rows),new_RAW_probability_values=len(rows),reused_canonical_evidence_values=len(rows),same_adaptive_pilot=True,extra_aligned_supervision_not_capacity_matched=True,no_native_or_semantic_confidence_claim=True)

if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E270/v1');reg=load('data/metadata/E270_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_surface_density_comparison','tests.test_open_vocabulary_channel_decoder'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 46 tests' in q.stderr,(q.stdout,q.stderr)
    wc=Counter(r['facs'] for r in toy_training());prior,prefix,alphabet,sm=source_oracle(wc);records=[]
    for label,mixed in (('RAW_M2',False),('RAW_LEX90_M2_10',True)):
        ptype='LEX90_M2_10' if mixed else 'OPEN_M2';complete=sum((prior(''.join(s),ptype) for n in range(5) for s in product('abxyz',repeat=n)),F());survival=sum((prefix(''.join(s)) for s in product('abxyz',repeat=5)),F())*(F(1,10) if mixed else F(1));assert complete+survival==1
        records.append(encode(dict(model=label,complete_word_cases=781,surviving_prefix_cases=3125,complete_mass=complete,surviving_mass=survival,combined_mass=complete+survival)))
    assert records==load(o/'sourcefree_RAW_mass.json')
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');targets=readgz('results/E268/v1/selected_targets.jsonl.gz');old=readgz('results/E269/v1/inverse_records.jsonl.gz');models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];storedmodels=readgz(o/'RAW_source_models.jsonl.gz');out=[];ctxchecks=wordcounts=0
    for mr in models:
        held=mr['fold'];wc=Counter(source[i]['facs'] for i in mr['fitting_source_indices']);prior,prefix,alphabet,sm=source_oracle(wc);ctxchecks+=len(sm['contexts']);wordcounts+=len(wc)
        assert encode(dict(fold=held,source=sm,RAW_vocabulary_counts=[dict(surface=w,count=n) for w,n in sorted(wc.items())]))==storedmodels[held]
        for index,r in enumerate(old):
            if r['fold']!=held:continue
            label=r['prior'];rawlabel=PAIRS[label];raw=prior(r['surface'],'OPEN_M2' if rawlabel=='RAW_M2' else 'LEX90_M2_10');canonical=F(*r['analysis']['evidence']);base={k:v for k,v in r.items() if k not in ('analysis','truth','prior')}
            out.append(encode(dict(**base,E269_inverse_index=index,pair=label,RAW_model=rawlabel,original_reference=targets[r['target_index']]['original_reference'],RAW_EOS_component=prior(r['surface'],'OPEN_M2'),comparison=comparison(canonical,raw))))
        dump(o/'audit_progress.json',dict(fold=held,comparisons=len(out),seconds=time.perf_counter()-begin))
        if time.perf_counter()-begin>600:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,comparisons=len(out)));sys.exit(2)
    assert out==readgz(o/'comparison_records.jsonl.gz') and len(out)==600
    assert summary(out)==load(o/'summary.json')
    previous=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=46,sourcefree_RAW_mass_cases=7812,RAW_models=5,exact_RAW_probability_values=600,reused_canonical_evidence_values=600,independent_RAW_source_contexts=ctxchecks,independent_RAW_vocabulary_counts=wordcounts,all_source_counts_probabilities_closed_label_posteriors_NLLs_refs_folds_group_metrics_pair_sets_and_predictions_exact=True,same_adaptive_pilot=True,extra_aligned_supervision_not_capacity_matched=True,no_native_or_semantic_confidence_claim=True,prior_unique_hash_checks=len(previous),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
