"""Shared owned/actual whole-pair receipt and record link checks; no image replay."""
from tools import E1082_io as io
def validate(spec,deliveries,intent,receipt,observation_path,observation_audit):
    assert set(deliveries)=={'ENGLISH','CHARACTERY'}and len(spec['targets'])==2
    assert type(receipt)is dict and receipt['status']=='COMPLETE'and receipt['pixel_emissions']==2 and type(receipt['pixel_emissions'])is int and receipt['observer_count']==1 and type(receipt['observer_count'])is int and receipt['independent_paleographic_verification']is False
    assert receipt['observation_SHA256']==io.sha(observation_path)and receipt['pair_view_intent_SHA256']==io.sha(intent['path'])
    assert io.read(intent['path'])==intent['value']and receipt['pair_emission_once']is True
    assert [r['role']for r in intent['value']['targets']]==['ENGLISH','CHARACTERY']
    for target,entry in zip(spec['targets'],intent['value']['targets']):
        role=target['role'];audit=deliveries[role]
        assert audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['primary']is True and audit['complete_ledgers_identical']is True and audit['all_owned_children_ended']and audit['source_identity_after']
        m=audit['projection']['summary']
        assert entry['source_SHA256']==target['original_image_SHA256']==m['decoded_SHA256']and entry['source_bytes']==target['original_image_bytes']==m['decoded_bytes']
        assert entry['capture_SHA256']==m['whole_capture_SHA256']and entry['encoded_ASCII_SHA256']==m['encoded_ASCII_SHA256']and entry['original_prefix']==m['original_prefix']and entry['presentation_prefix']=='data:image/jpeg;base64,'==m['presentation_prefix']
        assert entry['detail']=='original'and entry['dimensions']==target['dimensions']
    assert observation_audit['P0']=='PASS_SCOPED_PROVENANCE'and observation_audit['complete_ledgers_identical']is True and observation_audit['all_owned_children_ended']and observation_audit['source_identity_after']
    from tools.E1082_projection_A import inspect as A
    from tools.E1082_projection_B import inspect as B
    raw=io.local(observation_path).read_bytes();left=A(raw,spec);right=B(raw,spec);assert left==right==observation_audit['projection']
    return True
def save_final(path,value):
    io.write(path,value);assert io.read(path)==value;return io.sha(path)
