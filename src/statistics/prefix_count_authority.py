"""Apply the actual standing grant to one new frozen early-word/count study."""
PROJECTION='word2_length_full_count_page_separability_v1'

def require_application(prep,grant,grant_sha,code_sha,model_sha,app):
    if not isinstance(app,dict) or app.get('status')!='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY':raise PermissionError('Missing frozen application of existing standing grant')
    if grant.get('human_instruction')!='Authorize this test and matching routine tests within this boundary' or grant.get('requires_documented_frozen_routine_test')is not True or grant.get('no_expansion_of_sources_roles_or_external_actions')is not True:raise PermissionError('Actual standing grant required')
    for key in ('sources','groups','pages'):
        if prep.get(key)!=grant.get(key) or app.get(key)!=prep.get(key):raise PermissionError('Outside identical standing boundary')
    exact={'results/E1111/v1/ZL_EVA/occurrences.jsonl.gz':'fda116b2ac67af490709a4e680f21df49155b84402c3c3eff3323a57a5efd284','results/E1111/v1/IT_EVA/occurrences.jsonl.gz':'2ebc5680faae9a0834111eb98b223b2bca95f065ac75fd9d0a0f449163963a8b'}
    if prep['sources']!=exact or len(prep['groups'])!=17 or len(prep['pages'])!=34 or 'f57'in prep['groups'] or grant.get('no_raw_images_STA_other_VAL_FINAL_provider_TEST')is not True:raise PermissionError('No source/role/page expansion')
    expected=dict(standing_grant_sha256=grant_sha,protocol_sha256=prep['protocol_sha256'],code_freeze_sha256=code_sha,model_freeze_sha256=model_sha,projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1)
    if any(app.get(k)!=v for k,v in expected.items()) or prep['projection']!=PROJECTION or any(prep.get(k)!=1 for k in ('producer_passes_per_file','auditor_passes_per_file')) or grant.get('per_study_maximum')!={'producer_passes_per_file':1,'auditor_passes_per_file':1}:raise PermissionError('Bind frozen new study and pass limits')
    return True
