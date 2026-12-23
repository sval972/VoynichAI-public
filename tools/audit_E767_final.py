"""Frozen independent source/byte/container record check; no producer imports."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib, re
root = Path(__file__).resolve().parents[1]
out = root / 'results/E767/v1/admission'
def load(path): return json.loads((root / path).read_text())
def sha(path): return hashlib.sha256((root / path).read_bytes()).hexdigest()
def stamp(s): return datetime.fromisoformat(s)
checked = {}
for name in ['E767_preregistration.json', 'E767_code_freeze.json']:
    for p, h in load('data/metadata/' + name)['bindings'].items():
        assert sha(p) == h, p
        checked[p] = h
reg = load('data/metadata/E767_preregistration.json')
lead = reg['lead']
source = load(lead['source'])['result']
assert source[lead['start']:lead['end']] == reg['exact_PDF_URL']
stages = [json.loads(line) for line in (out / 'stage_trace.jsonl').read_text().splitlines()]
summary = load('results/E767/v1/admission/summary.json')
guard = load('logs/storage_resume_2026_10_03/E767_pipeline_v1_guard.json')
assert stages[0]['stage'] == 'guarded_parent_started' and stages[-1]['stage'] == 'pipeline_finished'
assert stages[0]['pid'] == guard['worker_pid']
times = [stamp(guard['started_utc'])] + [stamp(s['utc']) for s in stages] + [stamp(guard['finished_utc'])]
assert times == sorted(times)
assert stamp(load('results/E767/v1/qualification.json')['utc']) < stamp(load('data/metadata/E767_code_freeze.json')['utc']) < stamp(stages[0]['utc'])
for tag in ['E767_registration_v1', 'E767_qualification_v1', 'E767_code_freeze_v1', 'E767_pipeline_v1']:
    g = load('logs/storage_resume_2026_10_03/' + tag + '_guard.json')
    assert g['worker_returncode'] == 0 and not g['stop_reason'] and not g['storage_events']
start = load('results/E767/v1/admission/network_start.json')
sup = load('logs/E767_network_supervisor.json')
assert start['parent_pid'] == guard['worker_pid'] and sup['child_ended'] and start['GETs_planned'] == 1
ready = counts = False
retained = 0
status = None
if not sup['timeout'] and sup['returncode'] == 0:
    r = load('results/E767/v1/admission/entity_receipt.json')
    audit = load('results/E767/v1/admission/entity_audit.json')
    assert r['url'] == reg['exact_PDF_URL'] and r['GETs'] == 1
    assert stamp(start['utc']) <= stamp(r['finished_utc']) < stamp(sup['utc']) < stamp(audit['utc'])
    status = r.get('status')
    if r['body_path']:
        body = (root / r['body_path']).read_bytes()
        retained = len(body)
        assert retained == r['bytes'] <= 67108864 and sha(r['body_path']) == r['sha256']
        if r['stream'] is not None:
            s = r['stream']
            assert s['retained_bytes'] == retained and s['sha256'] == r['sha256'] and sha(s['error_graph_path']) == s['error_graph_sha256']
            assert not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity']
            ready = bool(r['error'] is None and r.get('resolved_url') == r['url'] and status == 200 and r['content_type'] == 'application/pdf'
                         and s['complete'] and s['eof_seen'] and s['termination'] == 'eof' and s['exception'] is None and body.startswith(b'%PDF-'))
    assert ready == audit['PDF_entity_ready']
    if ready:
        cs = load('logs/E767_container_supervisor.json')
        assert cs['child_ended']
        assert stamp(audit['utc']) < stamp(next(s for s in stages if s['stage'] == 'container_checks_started')['utc'])
        if not cs['timeout'] and cs['returncode'] == 0:
            c = load('results/E767/v1/admission/pypdf_container.json')
            assert c['source_sha256'] == r['sha256'] and not c['text_extracted'] and not c['images_rendered']
            if not c['encrypted'] and isinstance(c['pages'], int) and c['pages'] > 0:
                p = load('results/E767/v1/admission/Poppler_container.json')
                assert p['child_ended']
                pages = re.search(r'^Pages:\s+(\d+)', p.get('stdout', ''), re.M)
                encryption = re.search(r'^Encrypted:\s+(\S+)', p.get('stdout', ''), re.M)
                counts = bool(p.get('returncode') == 0 and not p.get('timeout') and pages and encryption and int(pages[1]) == c['pages'] and encryption[1] == 'no')
else:
    prefix = root / 'data/raw/external_methods/E767/entity.bin'
    retained = prefix.stat().st_size if prefix.exists() else 0
    assert not (out / 'pypdf_container.json').exists()
assert (summary['P1'] == 'PASS_COMPLETE_PDF_ENTITY') == ready and (summary['P2'] == 'PASS_BYTES_AND_CONTAINER_ONLY') == counts
assert summary['ordinary_GET_attempts'] == 1 and summary['managed_actions'] == summary['views'] == 0
assert summary['all_launched_children_ended'] and not summary['original_edition_rules_or_completeness_admitted']
result = dict(utc=datetime.now(timezone.utc).isoformat(), status='PASS', P0='PASS_SCOPED_CORRECTNESS_AND_PROVENANCE', P1=summary['P1'], P2=summary['P2'],
              checked_bindings=len(checked), ordinary_GET_attempts=1, retained_bytes=retained, HTTP_status=status,
              source_URL_exact=True, producer_imports=False, no_native_or_protected_body=True, views=0,
              shared_assumptions='Qualified HTTP adapter/installed pypdf and Poppler/runtime; not physical edition or completeness proof', scope_closed=True)
with (root / 'results/E767/v1/independent_audit.json').open('x', encoding='utf-8') as f:
    json.dump(result, f, indent=2); f.write('\n')
print(json.dumps(result))
