"""Whole final/source/controller/actor/ledger proof, reused in owned qualification."""
from collections import Counter
from datetime import datetime,timezone
from tools import E1091_io as io
from tools.E1091_contract import validate,typed
from tools.E1089_pair_links import save_final
SCRIPT='tools/run_E1091_final_OP.py'
def verify_audit(a,g,s,expected_script=SCRIPT,allow_owned=False):
    assert type(a)is type(g)is type(s)is dict and type(allow_owned)is bool and type(expected_script)is str
    assert g['script']==expected_script and type(g['worker_returncode'])is int and g['worker_returncode']==0 and g['storage_events']==[]and g['stop_reason']is None and type(g['worker_pid'])is int and g['worker_pid']>0
    for v in [a['utc'],g['started_utc'],g['finished_utc']]:assert type(v)is str and datetime.fromisoformat(v).utcoffset()==timezone.utc.utcoffset(None)
    assert g['started_utc']<=a['utc']<=g['finished_utc']and type(a['creator_pid'])is int and a['creator_pid']==g['worker_pid']and a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']is a['source_identity_after']is True and type(a['actors'])is list and [v['role']for v in a['actors']]==['A','B']
    assert io.parent.verify_map(a['bindings']);config=a['config'];c=io.read(config);assert io.validate_config(c,allow_owned)and all(c[k]==s[k]for k in ['source','source_bytes','source_SHA256','expected_page_count'])and io.sha(c['source'])==s['source_SHA256']and io.local(c['source']).stat().st_size==s['source_bytes']
    if allow_owned:io.owned(config);io.owned(c['source'])
    else:assert config==io.BASE+'/source_config.json'
    values=[]
    for actor in a['actors']:
        role=actor['role'];t=io.read(actor['terminal']);v=io.read(actor['result']);assert actor['success']is True and type(t['child_pid'])is type(t['parent_pid'])is type(v['pid'])is type(v['parent_pid'])is int and t['child_pid']==v['pid']and t['parent_pid']==v['parent_pid']==g['worker_pid']and t['child_ended']is True and type(t['returncode'])is int and t['returncode']==0 and t['timeout']is False
        command=[s['BUNDLED'],'-B','-X','utf8',str(io.R/'tools/E1091_worker.py'),role,config,actor['result']]+(['OWNED']if allow_owned else[]);assert t['command']==command and v['role']==role and v['source_SHA256']==s['source_SHA256']and v['runtime_gate_pass']is True and type(v['graph_callback_entries'])is int and v['graph_callback_entries']==1
        if not allow_owned:assert actor['result']==io.BASE+'/source_run/'+role+'.json'and actor['terminal']==io.BASE+'/source_run/'+role+'_terminal.json'
        else:io.owned(actor['result']);io.owned(actor['terminal'])
        link=v['ledger'];assert link['path']==actor['result']+'.ledger.json'and link['SHA256']==io.sha(link['path'])and all(a['bindings'][p]==io.sha(p)for p in [actor['result'],actor['terminal'],link['path'],config]);ledger=io.read(link['path']);assert ledger['status']==v['status']and typed(ledger['projection'])==typed(v['projection'])and ledger['runtime_gate_pass']is True and type(ledger['graph_callback_entries'])is int and ledger['graph_callback_entries']==1
        if v['status']=='COMPLETE':assert validate(dict(common=v['projection'],private=ledger['private']),role,s['expected_page_count'],s)
        else:assert v['status']=='CONTRACT_REFUSAL'and v['projection']is ledger['private']is None and type(ledger['private_error_class'])is str
        values.append(v)
    same=values[0]['status']==values[1]['status']and typed(values[0]['projection'])==typed(values[1]['projection']);projection=values[0]['projection']if same else None;ready=projection is not None and projection['graph_profile_supported']is True and projection['all_declared_fonts_supported']is True
    status='TWO_COMPLETE_SUPPORTED_GRAPH_CONTRACTS_AGREE'if ready else'TWO_COMPLETE_GRAPH_PROFILE_OR_FONT_REFUSALS'if projection is not None else'COMPLETE_GRAPH_CONTRACT_DISAGREEMENT'if not same else'GRAPH_CONTRACT_NOT_READY'
    assert a['complete_contracts_identical']is same and typed(a['projection'])==typed(projection)and a['primary']is(True if ready else None)and a['status']==status;return True
def public(a,s):
    rows=[]
    for actor in a['actors']:
        v=io.read(actor['result']);c=v['projection'];counts=Counter(row['classification']for row in c['font_records'])if c is not None and c['font_records']is not None else None
        rows.append(dict(role=actor['role'],status=v['status'],runtime_gate_pass=v['runtime_gate_pass'],graph_callback_entries=v['graph_callback_entries'],graph_profile_supported=None if c is None else c['graph_profile_supported'],all_declared_fonts_supported=None if c is None else c['all_declared_fonts_supported'],unique_declared_fonts=None if counts is None else sum(counts.values()),classification_totals=None if counts is None else{k:counts[k]for k in sorted(io.CLASSES)}))
    return dict(P0=a['P0'],status=a['status'],primary=a['primary'],complete_contracts_identical=a['complete_contracts_identical'],source_SHA256=s['source_SHA256'],source_bytes=s['source_bytes'],physical_PDF_page=2,expected_page_count=s['expected_page_count'],witnesses=rows,source_raster_or_image_calls=0,font_program_validity_verified=False,physical_glyph_truth_verified=False,source_identity_or_version_verified=False,native_Voynich_inference=False)
def render(a,s):
    import json
    payload=json.dumps(public(a,s),ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii');assert len(payload)<=s['summary_payload_cap'];raw=b'E1091 COMPLETE DECLARED FONT-RESOURCE GRAPH METADATA\n'+payload+b'\nMetadata eligibility is not font-program, physical-glyph or Voynich meaning proof.\n';assert len(raw)<=s['view_cap'];return raw
