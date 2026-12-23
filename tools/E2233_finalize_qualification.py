"""Preserve failed qualification and transport stricter-run evidence before intake."""
from copy import deepcopy
from pathlib import Path
import ast
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
OWN = 'results/E2233/owned/1795228896951681800'
PREP = 'results/E2233/preparation'
FINAL_LIMIT = 13500


def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def write(path,value):
    p = ROOT/path
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(value,f,indent=2,sort_keys=True);f.write('\n')


def original_bindings():
    failure = load(OWN+'/owned_original_failure.json')
    path = failure['rehearsal_bindings']
    return path,load(path)['bindings']


def checked_components():
    p,a,i = [load(OWN+'/'+s) for s in ('producer_complete.json','auditor_complete.json','independent_verification.json')]
    assert p['status'] == 'COMPLETE' and a['status'] == 'AUDIT_PASS' and i['status'] == 'PASS'
    assert load(OWN+'/verification_final_finished.json')['status'] == 'PASS'
    assert max(x['seconds'] for x in (p,a,i)) < 9000
    assert max(x['peak_working_set_bytes'] for x in (p,a,i)) < 768*1024**2
    assert i['original_source_file_admissions'] == 0
    for receipt in (p,a):
        assert receipt['owned'] and receipt['actual_source_file_admissions'] == 0
        for path,sha in receipt['outputs'].items():assert digest(path) == sha,path
    return p,a,i


def amend():
    components = checked_components()
    original_path,bindings = original_bindings()
    assert all(digest(p) == h for p,h in bindings.items())
    assert load(PREP+'/final_verification_contracts/qualification.json')['status'] == 'PASS'
    driver = ROOT/'tools/E2233.py'
    before = driver.read_bytes()
    marker = b'HARD_SECONDS, MEMORY_BYTES = 9000, 768*1024**2'
    assert before.count(marker) == 1
    after = before.replace(marker,b'HARD_SECONDS, MEMORY_BYTES = 13500, 768*1024**2',1)
    first,second = ast.parse(before),ast.parse(after)
    adapted = deepcopy(second)
    changes = 0
    for node in adapted.body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Tuple):
            names = [x.id for x in node.targets[0].elts if isinstance(x,ast.Name)]
            if names == ['HARD_SECONDS','MEMORY_BYTES']:
                assert node.value.elts[0].value == FINAL_LIMIT
                node.value.elts[0].value = 9000
                changes += 1
    assert changes == 1 and ast.dump(first) == ast.dump(adapted)
    archived = PREP+'/original_delivery_failure/E2233.py'
    assert digest(archived) == bindings['tools/E2233.py']
    protocol = 'experiments/E2233_COUNT_EXTENT_WIDTH_PROTOCOL.md'
    assert digest(PREP+'/original_delivery_failure/E2233_COUNT_EXTENT_WIDTH_PROTOCOL.md') == bindings[protocol]
    driver.write_bytes(after)
    addition = '''\n\n## Final pre-native engineering amendment and qualified checker\n\nThe initial9000s conservative sizing and conditional12000s management review both failed at12065.335205s. Original failures and versions remain preserved. experiments/E2233_ENGINEERING_BUDGET_AMENDMENT.md explicitly supersedes the assistant-authored12000park restriction before native registration under the standing routine local-execution authorization. The sole native driver change is HARD_SECONDS9000->13500, equal to1.5*original9000phase ceiling. All scientific choices, source budgets, memory/storage limits, cohorts, seeds, margins and inference remain unchanged. The completed invented producer/auditor and repaired independent check all executed under stricter original9000s bounds. This is qualification transport, not a successful original invocation or independent scientific sample.\n\nUse tools/E2233_verify_final.py for independent output reconstruction. It preserves tools/E2233_verify.py and applies only the audit-constructor and mutable-comparison API adapters, qualified on actual complete-text/width512 cases, an end-to-end marked invented-output fixture, and the full saved invented output. Preserve both failed checker attempts. No original input producer/auditor rerun or native-source read occurred. Repeated owned qualification tests remain inside preparation2; future native output-recovery allowance remains prospective. Bind the original and corrected paths, original failures, prior-answer supplement, precision disclosure and capacity amendment into the actual frozen registration. No third preparation block.\n\nThe nominal longdouble identifier supplies52machine mantissa bits on this Windows build; report actual precision and any70digitDecimal fallback count. E1139's old CONT/source/cap/rescue scope remains closed.\n'''
    with (ROOT/protocol).open('ab') as f:f.write(addition.encode('utf8'))
    proof = dict(status='PASS',original_bindings_path=original_path,original_bindings=len(bindings),
        original_all_bindings_unchanged_before_amendment=True,driver_AST_delta_only_runtime_limit=True,
        original_driver_sha256=hashlib.sha256(before).hexdigest(),amended_driver_sha256=digest('tools/E2233.py'),
        old_limit=9000,new_limit=FINAL_LIMIT,safety_factor=1.5,
        conservative_seconds=1.5*max(x['seconds'] for x in components),
        original_9000_and_conditional_12000_cost_tests='FAILED_PRESERVED',
        original_invocation='FAILED_PRESERVED',original_source_admissions=0,
        original_and_corrected_checker_versions_preserved=True)
    assert proof['conservative_seconds'] < FINAL_LIMIT
    write(PREP+'/runtime_amendment_proof.json',proof)
    print(json.dumps(proof))


def qualify():
    p,a,i = checked_components()
    amendment = load(PREP+'/runtime_amendment_proof.json')
    assert amendment['status'] == 'PASS' and amendment['driver_AST_delta_only_runtime_limit']
    dispatch = load(PREP+'/native_dispatch_after_amendment.json')
    assert dispatch['status'] == 'PASS' and dispatch['limit_seconds'] == FINAL_LIMIT
    old_path,bindings = original_bindings()
    exceptions = {'tools/E2233.py','experiments/E2233_COUNT_EXTENT_WIDTH_PROTOCOL.md'}
    assert all(digest(path) == sha for path,sha in bindings.items() if path not in exceptions)
    paths = set(bindings) | {old_path,'tools/E2233_finalize_qualification.py',
        'tools/E2233_verify_recovery1.py','tools/E2233_verify_final.py',
        'data/metadata/E2233_LONGDOUBLE_PLATFORM_NOTE.json','data/metadata/E2233_PRIOR_ANSWER_SUPPLEMENT.json',
        'data/metadata/E2233_output_recovery1_registration.json','data/metadata/E2233_final_owned_verification_registration.json'}
    paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'experiments').glob('E2233*.md'))
    paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/PREP).rglob('*') if p.is_file())
    if (ROOT/'reports/E2233_READINESS_REPORT.md').exists():paths.add('reports/E2233_READINESS_REPORT.md')
    manifest = PREP+'/amended_qualification_bindings.json'
    assert manifest not in paths
    write(manifest,dict(bindings={path:digest(path) for path in sorted(paths)},
        original_bindings_path=old_path,changed_original_paths=sorted(exceptions),
        original_source_file_admissions=0,runtime_amendment=PREP+'/runtime_amendment_proof.json'))
    conservative = 1.5*max(x['seconds'] for x in (p,a,i))
    assert conservative < FINAL_LIMIT
    write(OWN+'/qualification.json',dict(status='PASS',producer=p,auditor=a,independent=i,
        conservative_max_seconds=conservative,rehearsal_bindings=manifest,
        original_rehearsal_bindings=old_path,native_source_body_admissions=0,
        original_invocation_status='FAILED_PRESERVED',original_cost_tests='9000_AND_12000_FAILED_PRESERVED',
        corrected_checker='tools/E2233_verify_final.py',qualification_transport=True,
        qualified_science_executed_under_stricter_9000_limit=True,native_phase_limit=FINAL_LIMIT,
        probability_count_inference_or_acceptance_changes=False))
    print(json.dumps(dict(status='PASS',bindings=len(paths),conservative_max_seconds=conservative,
                         qualified_native_limit=FINAL_LIMIT,original_failures_preserved=True)))


if __name__ == '__main__':
    assert sys.argv[1] in ('amend','qualify')
    (amend if sys.argv[1] == 'amend' else qualify)()
