"""Independent retention/headers/context check, no source prose or image-pointer selection."""
import json,re,hashlib
from email.message import Message
from tools import E1095_io as io
from tools.E1095_context import validate_capture

def check():
    s=io.read(io.SPEC);root=io.BASE;meta=io.read(root+'/acquisition.json');capture=io.read(root+'/source_original_tool_chain.json');validate_capture(capture,io.read('data/metadata/E1095_source_tool_arguments.json'));g=io.guard('OP_E1095_source_v1')
    from tools.E1095_source_context_contract import check as source_context_check
    assert source_context_check(g,io.read(root+'/request_intent.json'),meta,s['url'],io.sha('data/metadata/E1095_source_tool_arguments.json'),io.sha(root+'/launch_permit.json'))
    assert meta['logical_open_calls']==1 and meta['requested_url']==s['url']
    entity=meta['entity'];path=s['raw_root']+'/retained_entity.bin'
    if entity is None:
        assert not io.local(path).exists()and meta['explicit_read_calls']==0 and meta['body_status']in ['TRANSPORT_ERROR','HEADER_OR_STATUS_REFUSAL','UNQUALIFIED_READER_REFUSAL']
    else:
        assert entity['path']==path and io.local(path).stat().st_size==entity['retained_bytes']and io.sha(path)==entity['sha256']and entity['read_api']=='HTTPResponse.read1'and not entity['unclassified_error_fragments_appended_to_entity']and meta['explicit_read_calls']==entity['explicit_read_calls']
        assert entity['retained_bytes']<=s['body_cap']+1
        if meta['body_status']=='COMPLETE':
            assert meta['status']==200 and meta['reported_url']==s['url']and entity['complete']and entity['eof_seen']and entity['termination']=='eof'and not entity['error_graphs']and entity['retained_bytes']<=s['body_cap']and not entity['late_returned_chunk_or_EOF']and entity['body_elapsed_seconds']<s['total_body_budget_seconds']and entity['declared_length_matches']is not False
            fields={}
            for k,v in meta['header_pairs']:fields.setdefault(k.lower(),[]).append(v)
            for k in ['content-type','content-length','content-encoding','transfer-encoding']:assert len(fields.get(k,[]))<=1
            m=Message();m['content-type']=fields['content-type'][0];assert m.get_content_type()in s['accepted_MIME'];params=m.get_params()[1:];assert not params or len(params)==1 and params[0][0].lower()=='charset'and type(params[0][1]) is str and re.fullmatch('[A-Za-z0-9._-]{1,64}',params[0][1],re.ASCII)
            if 'content-length'in fields:assert fields['content-length'][0].strip().isascii()and fields['content-length'][0].strip().isdigit()and int(fields['content-length'][0])==entity['retained_bytes']and entity['expected_length']==entity['retained_bytes']
            if 'content-encoding'in fields:assert fields['content-encoding'][0].strip().lower()=='identity'
            if 'transfer-encoding'in fields:assert 'content-length'not in fields and fields['transfer-encoding'][0].strip().lower()=='chunked'
    return dict(status='PASS_SCOPED_RETENTION_AND_CONTEXT',body_status=meta['body_status'],entity_admitted=meta['body_status']=='COMPLETE',new_source_requests=1,independent_metadata_decoders=False,strict_wire_framing_validation_claimed=False)
