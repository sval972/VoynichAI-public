"""Complete paired-capture/renderer/observer links; no rendering or source replay."""
from tools import E1089_io as io
from tools.E1089_driver import typed
def validate(s,raster,deliveries,pair,receipt,observation_path,observation_audit,pair_intent_path):
    assert type(raster['projection'])is list and len(raster['projection'])==2 and [v['renderer']for v in raster['projection']]==s['roles']
    assert all(type(a[k])is bool for a in [raster,observation_audit]+list(deliveries.values())for k in ['source_identity_after','all_owned_children_ended'])
    assert raster['primary']is True and raster['P0']=='PASS_SCOPED_PROVENANCE'and raster['source_identity_after']and raster['all_owned_children_ended']and set(deliveries)==set(s['roles'])
    assert type(pair)is dict and pair['once_each_in_order']is True and type(pair['source_image_calls'])is int and pair['source_image_calls']==2 and [t['role']for t in pair['targets']]==s['roles']
    assert type(receipt)is dict and receipt['status']=='COMPLETE'and type(receipt['pixel_emissions'])is int and receipt['pixel_emissions']==2 and type(receipt['observer_count'])is int and receipt['observer_count']==1 and receipt['independent_physical_verification']is False and receipt['pair_emission_once']is True and receipt['observation_SHA256']==io.sha(observation_path)and receipt['pair_intent_SHA256']==io.sha(pair_intent_path)and typed(io.read(pair_intent_path))==typed(pair)
    for result,entry in zip(raster['projection'],pair['targets']):
        role=entry['role'];a=deliveries[role];expected=entry['expected'];assert entry['call_path']==str(io.local(expected['path']))and result['renderer']==role and result['source_SHA256']==s['source_SHA256']and all(result[k]==expected[k]for k in ['path','bytes','SHA256','dimensions'])and io.sha(result['path'])==expected['SHA256']and io.local(result['path']).stat().st_size==expected['bytes']
        assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['complete_contracts_identical']is True and a['source_identity_after']and a['all_owned_children_ended'];m=a['projection'];assert m['role']==role and m['decoded_SHA256']==expected['SHA256']and type(m['decoded_bytes'])is int and m['decoded_bytes']==expected['bytes']and m['dimensions']==expected['dimensions']and m['whole_capture_SHA256']==entry['capture_SHA256']==io.sha(entry['capture'])and m['encoded_ASCII_SHA256']==entry['encoded_ASCII_SHA256']and m['original_prefix']==entry['original_prefix']and m['presentation_prefix']==entry['presentation_prefix']=='data:image/png;base64,'and m['image_bytes_or_base64_characters_changed']is False
    assert observation_audit['P0']=='PASS_SCOPED_PROVENANCE'and observation_audit['complete_contracts_identical']is True and observation_audit['all_owned_children_ended']and observation_audit['source_identity_after']
    targets=[dict(role=t['role'],dimensions=t['expected']['dimensions'])for t in pair['targets']];raw=io.local(observation_path).read_bytes();from tools.E1089_observation_A import inspect as A
    from tools.E1089_observation_B import inspect as B
    left=A(raw,s,targets);right=B(raw,s,targets);assert typed(left)==typed(right)==typed(observation_audit['projection'])and all(v['whole_frame_visible']for v in left['observation']['frames']);return True
def save_final(path,value):
    import json
    io.write(path,value)
    def unique(items):
        d={}
        for k,v in items:assert k not in d;d[k]=v
        return d
    def bad(x):raise ValueError('Nonfinite')
    raw=io.local(path).read_bytes();assert len(raw)<=8*1048576;back=json.loads(raw.decode('utf8'),object_pairs_hook=unique,parse_constant=bad);assert typed(back)==typed(value);return io.sha(path)
