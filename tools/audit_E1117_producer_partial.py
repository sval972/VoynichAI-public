"""Output-only independent support-failure audit; no original derived-source read."""
import gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1112_word_oracle import OraclePrior
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def main():
    start=time.monotonic();out=ROOT/'results/E1117/forensic_audit.json';assert not out.exists()
    approval=load('data/metadata/unseen_base_transport_human_approval.json');scope=load('data/metadata/E1117_preregistration.json')
    assert scope['approval_sha256']==sha('data/metadata/unseen_base_transport_human_approval.json')
    assert approval['status']=='APPROVED_BY_HUMAN' and scope['groups']==approval['groups'] and scope['pages']==approval['pages']
    for receipt in ('results/E1117/producer_partial_freeze.json','data/metadata/unseen_base_transport_code_freeze.json','data/metadata/unseen_base_transport_TRAIN_freeze.json'):
        for p,h in load(receipt)['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests',pattern='test_E1117_zero_density_failure.py'));assert tests.wasSuccessful()
    paths=['tools/audit_E1117_producer_partial.py','tests/test_E1117_zero_density_failure.py','experiments/E1117_PRODUCER_PARTIAL_AUDIT_ADDENDUM.md']
    freeze=ROOT/'data/metadata/E1117_forensic_audit_freeze.json';assert not freeze.exists()
    freeze.write_text(json.dumps(dict(before_output_inspection=True,scientific_primary=None,source_body_reads=0,
        bindings={p:sha(p) for p in paths}),indent=2)+'\n',encoding='utf-8')
    split=load('data/metadata/folio_split.json');checked=0;details=[];zeros=[]
    for config in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA'):
        model=gz(f'results/unseen_base_transport_preparation/{config}_full_TRAIN.json.gz')
        q,y=model['q_unit'],model['y_unit'];prior=OraclePrior(model['raw'],q);alphabet=set(prior.alphabet)
        contexts={(r['role'],r['b']):r['counts'] for r in model['rawqy']}
        rows=gz(f'results/E1117/v1/{config}/predictions.json.gz');zero_count=0
        for r in rows:
            assert r['analysis_role']=='validation' and r['group'] in scope['groups'] and r['page'] in scope['pages']
            assert split[r['group']]['split']=='validation' and r['page'] in split[r['group']]['pages']
            word=([q]+r['base']) if r['q'] else r['base'];assert word==r['word']
            assert r['previous_end']==(y if r['y'] else None) and r['previous_end_binary_only'] is True
            raw=prior.probability(word,r['role']);assert raw==F(r['p']['RAW'])
            mass=prior.mass(r['role'],True);c=contexts.get((r['role'],r['y']),{})
            adjusted=(int(c.get('1',0))+20*mass)/(sum(c.values())+20)
            factor=adjusted/mass if r['q'] else (1-adjusted)/(1-mass)
            assert factor==F(r['binary_factor']) and raw*factor==F(r['p']['RAW_QY'])
            if raw==0:
                unknown=sorted(set(word)-alphabet);assert unknown
                zeros.append(dict(configuration=config,source_index=r['source_index'],locus=r['locus'],index=r['index'],group=r['group'],page=r['page'],outside_alphabet_units=unknown,RAW='0',RAW_QY='0',ratio_undefined=True))
                zero_count+=1
            else:assert set(word)<=alphabet
            checked+=1
        details.append(dict(configuration=config,n=len(rows),zero_densities=zero_count))
    assert len(zeros)==1 and zeros[0]['configuration']=='ZL_STA' and zeros[0]['outside_alphabet_units']==['N1']
    assert not (ROOT/'results/E1117/v1/summary.json').exists() and not (ROOT/'results/E1117/v1/complete.json').exists()
    result=dict(forensic_audit_passed=True,original_scientific_primary=None,original_producer_partial_preserved=True,
        frozen_surface_likelihood_ratio_undefined=True,configurations=details,zero_density_records=zeros,
        exact_saved_densities_and_factors_checked=checked,seconds=time.monotonic()-start,
        E1111_source_ledger_reads=0,new_original_source_body_reads=0,no_primary_gain_or_bootstrap_computed=True,
        independent_source_identity_recheck_not_performed=True)
    assert time.monotonic()-start<600
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
