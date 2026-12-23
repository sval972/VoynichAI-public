from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io
a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='SOURCE_BOUND_CONTEXTS_ONLY' and a['P2']=='COMPLETE_SINGLE_OBSERVER_CONTEXT_REVIEW'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
p=io.read(io.BASE+'/run/producer/complete.json')['rows'];q=io.read(io.BASE+'/run/reference/complete.json')['rows'];assert p==q;rows=[]
for context in p:
 t=[x for x in context['tokens'] if x['in_run']];expected=context['location']['initial_codepoint'];raw=[ord(x['surface'][0]) for x in t];normalized=[ord(x['normalized_core'][0]) for x in t]
 rows.append(dict(ordinal=context['ordinal'],context_tokens=len(context['tokens']),run_length=len(t),distinct_normalized_run_words=context['distinct_normalized_words_in_run'],raw_surface_initials_all_match=all(x==expected for x in raw),normalized_initials_all_match=all(x==expected for x in normalized),initial_treatment='No leading-character change for these qualifying surfaces; preserve E115edge/NFC/vowel policy generally'))
io.write(io.BASE+'/presentation_summary.json',dict(utc=io.now(),display_only=True,independent_audit_sha256=io.sha(io.BASE+'/independent_audit.json'),rows=rows,total_context_token_occurrences=sum(x['context_tokens'] for x in rows),source_display_scalars=io.read(io.BASE+'/reading/intent.json')['scalars'],all_four_hash_distinctness_checks_visible_from_E844=True,new_single_observer_classifications=[dict(ordinal=x['ordinal'],category=x['category'],confidence=x['confidence']) for x in io.read(io.BASE+'/reading/annotations.json')['observations']],no_new_source_display_or_semantic_confirmation=True,current_result_tree_bytes_before_summary=sum(x.stat().st_size for x in io.local(io.BASE).rglob('*') if x.is_file())))
print(json.dumps(dict(rows=rows,total_context_tokens=sum(x['context_tokens'] for x in rows))))
