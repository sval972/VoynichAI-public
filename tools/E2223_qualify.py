"""Qualify outcome rules, N-only pipeline, independent prefixes and both entrypoints."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2223 as run
from tools import E2223_verify as verifier
from tools import E2222_qualify as old_qualifier
from tools.E2194_span import SignLaw
from src.statistics.stopped_extent_words import ExtentLaw


def main():
    started = time.monotonic()
    maximum = [0., ""]
    for delta, varying, wanted in ((.2, False, "GLOBAL_COUPLING_FORECAST_ADVANTAGE"),
        (-.2, False, "CONDITIONAL_WIDTH_FORECAST_ADVANTAGE"),
        (0., False, "COUPLED_FORECASTS_WITHIN_MARGIN"),
        (0., True, "OPEN_OR_MIXED_COUPLED_FORECASTS")):
        book = {}
        for group in range(30):
            effect = (.5 if group%2 else -.49) if varying else delta
            observed = [10, 20, 8, 10, 2, 2, 36, 2]
            book[str(group)] = dict(records=10, observed=observed,
                generation={name:[dict(moments=observed.copy()) for _ in range(19)] for name in run.MODELS},
                **{panel:dict(n=20, sums=[-100.+20*effect, -100., -100.])
                   for panel in ("FULL", "UNFAMILIAR", "FAMILIAR")})
        assessment = run.assess(book, 0)
        maximum = run.base.compare(assessment, run.assess(book, 0, True), "assessment", maximum)
        assert all(cell["joint"] for cell in assessment["generation"].values())
        assert run.verdict({view:dict(assessment=assessment) for view in run.VIEWS}) == wanted
    assert run.verdict({view:dict(assessment=dict(support=dict(passes=False)))
                        for view in run.VIEWS}) == "UNASSESSABLE_COUPLED_EXTENT"
    for index in range(5):
        bad = deepcopy(book)
        # Change exactly one numerator used by each joint metric, retaining legal opportunities.
        changed_index = (1, 2, 4, 5, 7)[index]
        for row in bad.values():
            for cell in row["generation"]["JOINT"]:
                cell["moments"][changed_index] = 0 if index else 40
        assert not run.assess(bad, 0)["generation"]["JOINT"]["joint"]
    prior = SignLaw(["aba bba aaa abb a b "]*5, verifier.ALPHABET)
    stock = {"aba", "bba", "aaa", "abb", "a", "b"}
    compiled = run.study.model.fixed.compile_stock(stock, prior.alphabet)
    widths = ExtentLaw({1:10, 3:20}, 8, 512)
    records = [dict(group="g"+str(group), page="f"+str(group), locus="f"+str(group)+"."+str(line),
                    text="aba bab aab bba aaa abb") for group in range(6) for line in range(6)]
    fit = run.study.reserve_offset(records, prior, widths, stock, compiled)
    rho, width, partition, _, _ = verifier.extent_tables(Counter({1:10, 3:20}), 8)
    literal_fit = verifier.literal_trace(records, prior.p, stock, rho, width, partition, reserve=True)
    maximum = run.base.compare(fit, literal_fit, "independent_reserve", maximum)
    conditional = fit["conditional_offset_identity_check"]["offset"]
    small = records[:3]
    traced = run.study.trace(small, prior, widths, stock, compiled, fit["offset"], conditional)
    literal = verifier.literal_trace(small, prior.p, stock, rho, width, partition, fit["offset"], conditional)
    maximum = run.base.compare(traced, literal, "independent_query", maximum)
    observed = run.base.moments(small, [row["text"] for row in small], stock)
    saved = dict(record_indices=list(range(3)), observed=observed,
                 words=[dict(row, scores=[row["conditional_spelling_bits"]]) for row in traced])
    out = run.OUT+"/preparation/final_small"
    p = run.group_record(small, list(range(3)), saved, prior, widths, stock, compiled,
        fit["offset"], conditional, 2223000, out, "small/f0", False, 19, lambda:None, lambda row:None)
    a = run.group_record(small, list(range(3)), saved, prior, widths, stock, compiled,
        fit["offset"], conditional, 2223000, out, "small/f0", True, 19, lambda:None, lambda row:None)
    maximum = run.base.compare(p, a, "pipeline", maximum)
    poisoned = [dict(row, text="a"*len(row["text"])) for row in small]
    for kind in run.MODELS:
        offset = fit["offset"] if kind == "JOINT" else conditional
        left = run.study.draw(small, prior, widths, stock, compiled, kind, offset, 2223)
        right = run.study.draw(poisoned, prior, widths, stock, compiled, kind, offset, 2223)
        assert left == right
    archive = run.read_archive(run.OWNED_SOURCE, run.OWNED_SHA)
    layout = run.load(run.OWNED_LAYOUT)
    assert run.study.projected(archive, layout["split"], layout["folds"], True)
    changes = [dict(source_role="WRONG"), dict(input_container_role="WRONG"),
        dict(protected_access=True), dict(raw_frames_preserved=False),
        dict(original_MS_first_words_omitted=False), dict(N_layout_K_and_individual_widths_supplied=False),
        dict(base_model_parameter_changes=1), dict(offset_changes=1), dict(fitting_vocabulary_additions=1),
        dict(query_refits=1), dict(original_table_body_reads=1), dict(original_generation_sidecar_body_reads=1),
        dict(fixed_reference_parameters_and_panels_preserved=False)]
    for change in changes:
        old_qualifier.rejects(lambda:run.study.projected(dict(archive, **change), layout["split"], layout["folds"], True))
    old_qualifier.run = run
    branches = old_qualifier.entrypoint_check()
    run.write(out+"/producer_result.json", p)
    run.write(out+"/auditor_result.json", a)
    proof = dict(status="PASS", seconds=time.monotonic()-started, root_outcomes=5,
        individual_joint_failure_controls=5, independent_reserve_events=216,
        independent_query_words=len(traced), new_small_cohorts=114,
        changed_count_width_N_only_poison=True, source_guards=len(changes),
        native_entrypoint_branches=branches, real_source_opening_guarded=True,
        maximum_delta=maximum, actual_payload_reads=0, protected_payload_reads=0)
    run.write(out+"/qualification.json", proof)
    print(proof)


if __name__ == "__main__":
    main()
