"""Qualify readable selection outcomes, literal calculations and actual wrapper branches."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2224 as run
from tools import E2224_verify as verifier
from tools.E2222_qualify import rejects


def entrypoint_check():
    freeze, registration_bytes = "f"*40, b'{"source_free":true}\n'
    originals = dict(load=run.load, run_once=run.run_once, read_archive=run.read_archive,
        command=run.subprocess.check_output, digest=run.files.digest, argv=sys.argv)
    calls = []
    def command(arguments, **kwargs):
        if arguments == ["git", "rev-parse", "HEAD"]:
            return freeze+"\n"
        assert arguments[:2] == ["git", "show"]
        path = arguments[2].split(":", 1)[1]
        assert path in (run.REG, run.CODE, run.PROTOCOL)
        return registration_bytes if path == run.REG else (ROOT/path).read_bytes()
    def digest(path):
        return (sha256(registration_bytes).hexdigest() if Path(path).resolve() == (ROOT/run.REG).resolve()
                else originals["digest"](path))
    def forbidden(*args, **kwargs):
        raise AssertionError("Original source opening attempted")
    def phase(path, expected, out, audit, commit, owned=False):
        assert (path, expected) == next(iter(run.SOURCE.items()))
        assert out == run.OUT and commit == freeze and not owned
        calls.append("auditor" if audit else "producer")
        return dict(status="SOURCE_FREE_SENTINEL", audit=audit, actual_input_admissions=0)
    try:
        run.load = lambda path: (dict(source=run.SOURCE, bindings={}, qualification="fake")
            if path == run.REG else dict(status="COMPLETE", freeze_commit=freeze, outputs={})
            if path.endswith("/producer_complete.json") else dict(status="PASS"))
        run.subprocess.check_output, run.files.digest = command, digest
        run.read_archive, run.run_once = forbidden, phase
        for audit in (False, True):
            sys.argv = [run.CODE, "--freeze-commit", freeze]+(["--audit"] if audit else [])
            output = StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue()) == dict(status="SOURCE_FREE_SENTINEL", audit=audit, actual_input_admissions=0)
    finally:
        run.load, run.run_once, run.read_archive = originals["load"], originals["run_once"], originals["read_archive"]
        run.subprocess.check_output, run.files.digest, sys.argv = originals["command"], originals["digest"], originals["argv"]
    assert calls == ["producer", "auditor"]
    assert not (ROOT/run.OUT/"producer_started.json").exists()
    return calls


def branch_book(delta=0., varying=False):
    frames, book = {}, {}
    for page in range(30):
        effect = (.5 if page%2 else -.49) if varying else delta
        frames[str(page)] = [dict(order=page, words=[["aa", "aa"] for _ in range(20)])]
        events = [[page, position, True, .3, [-10., -10., -10., -10.],
                   [-10., -10., -10.+effect, -10.]] for position in range(20)]
        book[str(page)] = dict(forms={form:dict(events=deepcopy(events)) for form in run.FORMS})
    run.paired_accounting(frames, book)
    return book


def main():
    started, maximum = time.monotonic(), [0., ""]
    for delta, varying, wanted in ((.2, False, "READABLE_UNFAMILIAR_REUSE_ADVANTAGE"),
        (-.2, False, "READABLE_UNFAMILIAR_REUSE_PENALTY"),
        (0., False, "READABLE_UNFAMILIAR_REUSE_WITHIN_MARGIN"),
        (0., True, "OPEN_OR_MIXED_READABLE_WORD_SELECTION")):
        book = branch_book(delta, varying)
        assessment = run.assess(book)
        maximum = run.compare(assessment, run.assess(book, True), "assessment", maximum)
        assert run.verdict(assessment) == wanted
    assert run.verdict(dict(forms={form:dict(UNFAMILIAR=dict(support=dict(passes=False)))
                                    for form in run.FORMS})) == "UNASSESSABLE_READABLE_WORD_SELECTION"
    alphabet = tuple("abcɣ\u0301\ue000\x00 ")
    prior = run.study.factored.FactoredPrior(["aba bb a a\u0301 \ue000b a\x00b "]*5, alphabet)
    counts = {"a":8, "aa":4, "ab":2, "a\u0301":2, "\ue000b":1, "a\x00b":1}
    index = run.study.frequency.FrequencyIndex(counts, alphabet)
    mutation = run.study.reuse.MutationIndex(index.stock, alphabet)
    records = [dict(order=record, fold=1, words=[[word, word] for word in
        ("aba", "ba", "aa", "bb", "a\u0301", "\ue000b", "a\x00b", "bc")]) for record in range(6)]
    p = run.study.page_trace(records, 0, prior, index, mutation)
    a = run.study.page_trace(records, 0, prior, index,
                             run.study.reuse.MutationIndex(index.stock, alphabet, True), True)
    dense_checks = []
    literal = verifier.literal_trace(records, 0, prior, counts, index.compiled, {}, dense_checks)
    maximum = run.compare(p, a, "producer_auditor", maximum)
    maximum = run.compare(p, literal, "literal_components", maximum)
    frames = {"g"+str(page):[dict(row, order=100*page+row["order"]) for row in records] for page in range(6)}
    fit = run.study.reserve_fit(frames, 0, 0, prior, index, mutation)
    literal_fit = verifier.reserve_fit(frames, 0, 0, prior, counts, index.compiled, {}, dense_checks)
    literal_fit = {key:value for key, value in literal_fit.items() if key in fit}
    unpacked = [dict(order=row[0], position=row[1], unknown=row[2], unknown_probability=row[3], components=row[4])
                for row in literal_fit["trace"]]
    maximum = run.compare(fit, dict(literal_fit, trace=unpacked), "literal_fit", maximum)
    assert fit["support"]["passes"]
    for row in p:
        scores = run.study.scores(row, fit["models"])
        if row["unknown"]:
            assert abs(scores[3]-scores[0]) < 1e-9
        assert run.pack(row) == [row["order"], row["position"], row["unknown"], row["unknown_probability"], row["components"]]
    toy = {str(fold):[dict(order=fold, fold=fold, words=[["a"*(fold+1), "b"]])] for fold in range(5)}
    original = run.study.fitting_index(toy, alphabet, 0, 0).counts
    changed = deepcopy(toy)
    changed["0"][0]["words"] = [["cc", "cc"]]
    changed["1"][0]["words"] = [["ccc", "ccc"]]
    assert run.study.fitting_index(changed, alphabet, 0, 0).counts == original
    assert run.study.fitting_index(changed, alphabet, 0, 0, True).counts == original
    archive = run.read_archive(run.OWNED_SOURCE, run.OWNED_SHA)
    assert run.study.projected(archive, True)
    changes = [dict(source_role="WRONG"), dict(input_container_role="WRONG"), dict(protected_access=True),
        dict(first_source_words_omitted=False), dict(original_paired_source_frames_preserved=False),
        dict(original_case_Unicode_marks_internal_space_encoding_preserved=False),
        dict(word_widths_alphabet_counts_layout_supplied=False), dict(word_frozen_page_rows=False),
        dict(original_source_archives_opened=1), dict(original_table_body_reads=1),
        dict(original_generation_sidecar_body_reads=1), dict(model_alphabet=[])]
    for change in changes:
        rejects(lambda:run.study.projected(dict(archive, **change), True))
    branches = entrypoint_check()
    out = run.OUT+"/preparation/final_small"
    run.write(out+"/producer_trace.json", p)
    run.write(out+"/auditor_trace.json", a)
    run.write(out+"/literal_trace.json", literal)
    proof = dict(status="PASS", seconds=time.monotonic()-started, root_outcomes=5,
        source_guards=len(changes), literal_query_components=len(p), literal_reserve_components=288,
        independent_dense_checks=len(dense_checks), Unicode_case_marks_private_NUL=True,
        held_reserve_frequency_isolation=True, frequency_unfamiliar_BASE_identity=True,
        compact_output_roundtrip=True, native_entrypoint_branches=branches,
        real_source_opening_guarded=True, maximum_delta=maximum,
        actual_payload_reads=0, protected_payload_reads=0)
    run.write(out+"/qualification.json", proof)
    print(proof)


if __name__ == "__main__":
    main()
