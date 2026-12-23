"""Display/exposure summary of independently verified results; no new source body."""
from pathlib import Path
import sys,json
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E844_io as io
a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['assessment']['P1']=='QUALIFIED_FIXED_DEVELOPMENT_CONTROL'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
p=io.read(io.BASE+'/run/producer/complete.json')['rows'];q=io.read(io.BASE+'/run/reference/complete.json')['rows'];rows=[];locations={};paragraphs={};tokens={}
with localcontext() as ctx:
 ctx.prec=24
 for x,y in zip(p,q):
  s=x['summary'];b=y['summary'];v=s['view'];iid=D(s['iid_expected_point']);perm=D(s['permutation_expected_point'])
  rows.append(dict(view=v,N=s['N'],segments=s['segments'],windows=s['windows'],maximal_runs=s['maximal_qualifying_runs'],matching_windows=s['matching_windows'],maximum_run=s['maximum_run'],iid_expected_display=str(+iid),permutation_expected_display=str(+perm),observed_over_permutation_display=str(D(s['matching_windows'])/perm) if perm else None,expectation_bounds=b['permutation_expected_bounds'],initial_codepoints_observed=len(s['initial_counts'])))
  for part in x['sample']['paragraphs']:
   m=part['metadata'];paragraphs[m['path']]=dict(byte_start=m['source_byte_start'],byte_end=m['source_byte_end'],raw_sha256=m['source_raw_sha256'])
   for t in part['chunks']:tokens[(m['path'],t['ordinal'])]=t['eligible']
  for run in s['run_records']:
   key=(run['paragraph'],run['first_ordinal'],run['last_ordinal']);locations.setdefault(key,dict(**run,views=[]))['views'].append(v)
size=sum(f.stat().st_size for f in io.local(io.BASE).rglob('*') if f.is_file())
io.write(io.BASE+'/presentation_summary.json',dict(utc=io.now(),display_only=True,independent_audit_sha256=io.sha(io.BASE+'/independent_audit.json'),rows=rows,unique_qualifying_locations=list(locations.values()),unique_selected_paragraphs=len(paragraphs),unique_selected_chunks=len(tokens),unique_selected_eligible_chunks=sum(tokens.values()),bytes_current_result_tree_before_summary=size,expected_new_storage_30MiB_exceeded=size>30*1024**2,storage_estimate_was_not_a_hard_admission_gate=True,no_tail_probability_or_independent_replication_claim=True,no_new_source_body_read=True))
print(json.dumps(dict(rows=rows,unique_locations=len(locations),selected_paragraphs=len(paragraphs),current_bytes=size)))
