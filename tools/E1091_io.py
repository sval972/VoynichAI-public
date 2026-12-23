"""Versioned owned manifests, fixed actual release, and unchanged full parent gates."""
from pathlib import Path
import re,hashlib
from tools import E1089_io as parent
R=parent.R;BASE='results/E1091/v1';SPEC='data/metadata/E1091_input_spec.json';REG='data/metadata/E1091_preregistration.json';FREEZE='data/metadata/E1091_code_freeze.json'
local=parent.local;read=parent.read;write=parent.write;sha=parent.sha;now=parent.now;env=parent.env;guard=parent.guard
def owned(p):
    q=local(p);assert q.is_relative_to(local(BASE+'/qualification'));return q
def verify(manifest=FREEZE,expected_context=None):
    assert manifest==FREEZE or re.fullmatch(r'data/metadata/E1091_owned_code_manifest_v[1-9][0-9]*\.json',manifest)
    assert parent.verify(parent.FREEZE,expected_context)and parent.verify_map(read(manifest)['bindings']);return True
def source_untouched():
    hold=read('data/metadata/E1089_source_hold_after_E1090.json');assert all(not local(p).exists()for p in hold['currently_absent_unexecuted_paths']);return True
def storage():
    paths=set()
    for directory,pattern in [('tools','*E1091*'),('data/metadata','E1091*'),('experiments','E1091*'),('reports','E1091*'),('results/E1091','*'),('logs/storage_resume_2026_10_03','OP_E1091*')]:paths.update(p for p in(R/directory).rglob(pattern)if p.is_file())
    n=sum(p.stat().st_size for p in paths);s=read(SPEC);assert n+s['reserve']<s['artifact_cap'];parent.storage();return n
class UnsupportedGraph(ValueError):pass
def refuse(reason):raise UnsupportedGraph(reason)
CLASSES={'EMBEDDED_TYPE3_CHARPROCS_DECLARED','EMBEDDED_FONT_PROGRAM_DECLARED','STANDARD_FONT_SUBSTITUTE_DECLARED','UNSUPPORTED_FONT_PROFILE'}
FAULTS={'failure','missing','deadline','wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing','binding_mutation','canonical_mutation','private_index_mutation','private_trace_mutation','ledger_missing','ledger_mutation','ledger_truncation','input_mutation'}
def validate_config(c,is_owned):
    assert type(c)is dict and type(is_owned)is bool
    required={'source','source_bytes','source_SHA256','expected_page_count'}|({'owned_manifest'}if is_owned else set());allowed=required|({'faults'}if is_owned else set());assert required<=set(c)<=allowed
    assert type(c['source'])is str and c['source']and type(c['source_bytes'])is type(c['expected_page_count'])is int and 0<c['source_bytes']<=1048576 and 2<=c['expected_page_count']<=10000 and type(c['source_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',c['source_SHA256'])
    if is_owned:
        assert type(c['owned_manifest'])is str and re.fullmatch(r'data/metadata/E1091_owned_code_manifest_v[1-9][0-9]*\.json',c['owned_manifest']);faults=c.get('faults',{});assert type(faults)is dict and set(faults)<={'A','B'}and all(type(v)is str and v in FAULTS for v in faults.values())
    return True
def common(count,records,reason=None):
    if reason is not None:return dict(format='PDF',page_count=count,physical_PDF_page=2,graph_profile_supported=False,all_declared_fonts_supported=None,font_records=None)
    assert type(records)is dict and all(type(k)is int and k>0 and v in CLASSES for k,v in records.items())
    rows=[dict(xref=k,classification=v)for k,v in sorted(records.items())];return dict(format='PDF',page_count=count,physical_PDF_page=2,graph_profile_supported=True,all_declared_fonts_supported=all(v!='UNSUPPORTED_FONT_PROFILE'for v in records.values()),font_records=rows)
