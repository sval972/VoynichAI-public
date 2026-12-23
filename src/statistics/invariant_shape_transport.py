"""Length-only reused-VAL transport with same-marginal J/class mixture."""
import math
from src.statistics.noninitial_transport import project as old_project
from tools.E1151_oracle import project as old_oracle_project
from src.statistics.invariant_wordshape import project as shape_project
from src.statistics.persistent_profiles import mixtures
from src.statistics.profile_joint_generation import count_log
from src.statistics.shared_count_transport import logmean
PROJECTION='noninitial_word_lengths_full_firstword_integrated_v1'

def project(lines,scope,split,alphabet,audit=False):
    originals=(old_oracle_project if audit else old_project)(lines,scope,split,alphabet);result=[]
    for r in originals:
        if audit:
            lengths=[];n=0
            for u in r['tail']:
                if u==' ':assert n>0;lengths.append(n);n=0
                else:n+=1
            assert n>0;lengths.append(n);assert len(lengths)==r['K']-1 and sum(lengths)<=4096;shape=dict(lengths=lengths,K=r['K'],observed_words=len(lengths))
        else:shape=shape_project(r['tail'],r['K'])
        result.append(dict(**{k:r[k] for k in ('source_index','locus','page','group','original_derived_start','original_derived_end_exclusive')},**shape,analysis_role='validation',actual_glyphs_or_firstword_supplied=False))
    return result

def evaluate(rows,folds):
    if [f['fold'] for f in folds]!=list(range(5)):raise ValueError('Five frozen group-level choices')
    parts=[]
    for f in folds:
        common=count_log([r['K'] for r in rows],f['mu']);style=mixtures([r['component_log_probabilities'][str(f['fold'])] for r in rows],f['prior_A']);parts.append(dict(fold=f['fold'],common_count_log_probability=common,style_log_probabilities={m:style[m] for m in ('GROUP_STYLE','IID_STYLE')},full_group_log_probabilities={m:common+style[m] for m in ('GROUP_STYLE','IID_STYLE')}))
    total={m:logmean([p['full_group_log_probabilities'][m] for p in parts]) for m in ('GROUP_STYLE','IID_STYLE')};gain=(total['GROUP_STYLE']-total['IID_STYLE'])/math.log(2)
    if len(rows)==1 and gain!=0:raise ArithmeticError('Singleton same-marginal identity')
    return dict(folds=parts,full_length_record_log_probabilities=total,gain_bits=gain)

def require_application(prep,grant,grant_sha,code_sha,model_sha,app):
    if not isinstance(app,dict) or app.get('status')!='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY':raise PermissionError('Missing frozen application of existing standing grant')
    if grant.get('human_instruction')!='Authorize this test and matching routine tests within this boundary' or grant.get('requires_documented_frozen_routine_test')is not True or grant.get('no_expansion_of_sources_roles_or_external_actions')is not True:raise PermissionError('Standing grant absent or narrowed')
    for key in ('sources','groups','pages'):
        if prep.get(key)!=grant.get(key) or app.get(key)!=prep.get(key):raise PermissionError('Outside identical standing boundary')
    exact={'results/E1111/v1/ZL_EVA/occurrences.jsonl.gz':'fda116b2ac67af490709a4e680f21df49155b84402c3c3eff3323a57a5efd284','results/E1111/v1/IT_EVA/occurrences.jsonl.gz':'2ebc5680faae9a0834111eb98b223b2bca95f065ac75fd9d0a0f449163963a8b'}
    if prep['sources']!=exact or len(prep['groups'])!=17 or len(prep['pages'])!=34 or 'f57'in prep['groups'] or grant.get('no_raw_images_STA_other_VAL_FINAL_provider_TEST')is not True:raise PermissionError('No boundary expansion')
    expected=dict(standing_grant_sha256=grant_sha,protocol_sha256=prep['protocol_sha256'],code_freeze_sha256=code_sha,model_freeze_sha256=model_sha,projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1)
    if any(app.get(k)!=v for k,v in expected.items()) or prep['projection']!=PROJECTION or any(prep.get(k)!=1 for k in ('producer_passes_per_file','auditor_passes_per_file')) or grant.get('per_study_maximum')!={'producer_passes_per_file':1,'auditor_passes_per_file':1}:raise PermissionError('Application does not bind frozen protocol/code/model/pass budget')
    return True
