"""Preserve failed V1; diagnose fresh-set cache identity from frozen outputs.

No solver/producer changes, no native inputs or new runs.
"""
from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.research_checkpoint_helpers import registration_commit
verify_bindings(load('data/metadata/E606_output_freeze.json')['bindings']);guard=load('logs/storage_resume_2026_10_03/E606_INDEPENDENT_FORMAL_UD_FULL_KEY_AUDIT_guard.json');assert guard['worker_returncode']==1 and not guard['storage_events'] and not guard['stop_reason'];models={m['model_id']:m for m in load('results/E606/v1/models.json')};cache={};diagnosis=None
for path in load('results/E606/v1/summary.json')['decision_batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            row=json.loads(line);r=row['result']
            if r['status']!='POSSIBLE':continue
            m=models[row['model_id']];s=m['spec'];w=r['witness'];key=tuple(map(tuple,w['bindings']));fresh=tuple(sorted(set(s['atom_alphabet'])-{c for g in s['observed_option_groups'] for raw in g for c in raw}));sig=(m['mode'],m['profile'],key)
            if sig in cache and cache[sig]['fresh_atoms']!=fresh and w['unassigned_units']:
                diagnosis=dict(status='DIAGNOSED_AUDITOR_CACHE_SCOPE_ERROR',first_conflicting_query=row['query_id'],model_id=row['model_id'],previous=cache[sig],current=dict(fresh_atoms=fresh,reported_fresh_completion_lower_bound=w['fresh_singleton_UD_completion_lower_bound']),same_partial_bindings=key,reason='Fresh singleton completion family depends on observed-atom complement; V1cache omitted it',producer_or_theorem_change_required=False);break
            cache.setdefault(sig,dict(query_id=row['query_id'],model_id=row['model_id'],fresh_atoms=fresh,reported_fresh_completion_lower_bound=w['fresh_singleton_UD_completion_lower_bound']))
    if diagnosis:break
assert diagnosis;out=Path('results/E606/v1/audit_cache_failure_diagnosis.json');assert not out.exists();dump(out,diagnosis);original=Path('tools/verify_E606_formal_ud_dictionary.py');target=Path('tools/verify_E606_formal_ud_dictionary_v2.py');assert not target.exists();source=original.read_text(encoding='utf8');old="sig=(family_id,tuple(sorted(key.items())))";new="sig=(family_id,tuple(sorted(key.items())),tuple(sorted(set(alphabet)-{c for g in groups for raw in g for c in raw})))";assert source.count(old)==1;target.write_text(source.replace(old,new),encoding='utf8');note=Path('research/notes/E606_AUDIT_FRESH_SET_CACHE_CORRECTION.md');assert not note.exists();note.write_text('''# E606 audit cache scope correction

V1 independent audit failed before promotion. Some cases share a mode/profile and partial key but differ in which atoms appear anywhere in their OR alternatives. Their explicit fresh-singleton completion families differ. V1 cached that family by mode/profile/key only. The frozen-output diagnostic identifies an exact collision without invoking a producer or solver. V2 adds the complete fresh-atom tuple to the cache key. It changes no full-key enumeration, UD oracle, equations, acceptance threshold, producer result, source or theorem. All old failed logs and the original auditor remain intact. V2 must pass the entire frozen matrix before qualification. This is a logical auditor defect, not a storage error or a rejected mathematical prediction.
''',encoding='utf8');paths=[target.as_posix(),note.as_posix(),out.as_posix(),'tools/diagnose_and_freeze_E606_audit_cache_v2.py','logs/storage_resume_2026_10_03/E606_INDEPENDENT_FORMAL_UD_FULL_KEY_AUDIT.log','logs/storage_resume_2026_10_03/E606_INDEPENDENT_FORMAL_UD_FULL_KEY_AUDIT_guard.json'];p=Path('data/metadata/E606_audit_cache_amendment_v2.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_v2_audit=True,original_auditor_sha256=sha(original),producer_and_results_unchanged=True,bindings={s:sha(s) for s in paths}));registration_commit('E606_AUDIT_V2',paths+[p.as_posix()],'Preserve and correct independent audit cache omission for fresh atoms');print(diagnosis)
