"""Frozen paired event estimators for the readable allocation calibration."""
from math import fsum

from tools.E2211 import estimate

FORMS = ("facs", "dipl")
SEED = 2219000
MARGIN = .02


def assess(book, audit=False):
    words = sum(row["forms"]["facs"]["words"] for row in book.values())
    support = dict(words=words, events=len(book), passes=words >= 1000 and len(book) >= 25)
    residuals = {}
    summaries = {}
    for form in FORMS:
        observed = {page: row["forms"][form]["observed_unfamiliar"] /
                    row["forms"][form]["words"] for page, row in book.items()}
        expected = {page: row["forms"][form]["expected_unfamiliar"] /
                    row["forms"][form]["words"] for page, row in book.items()}
        residuals[form] = {page: observed[page] - expected[page] for page in book}
        summaries[form] = dict(observed=fsum(observed.values())/len(book) if book else None,
            expected=fsum(expected.values())/len(book) if book else None,
            negative_events=sum(value < 0 for value in residuals[form].values()),
            primary=estimate(residuals[form], SEED, MARGIN, audit)
                    if support["passes"] else dict(status="UNASSESSABLE"))
    differences = {page: residuals["dipl"][page]-residuals["facs"][page] for page in book}
    paired = estimate(differences, SEED, MARGIN, audit) if support["passes"] else dict(status="UNASSESSABLE")
    same_width = {page: row["same_width"] for page, row in book.items() if row["same_width"]["words"]}
    companion_support = dict(words=sum(row["words"] for row in same_width.values()),
                             events=len(same_width), zero_events=len(book)-len(same_width))
    companion_support["passes"] = companion_support["words"] >= 1000 and len(same_width) >= 25
    companion = {page: row["expanded_minus_written_residual_sum"]/row["words"]
                 for page, row in same_width.items()}
    return dict(support=support, forms=summaries, paired_expansion_change=paired,
        same_width_companion=dict(support=companion_support,
            expansion_change=estimate(companion, SEED+100, MARGIN, audit)
                             if companion_support["passes"] else dict(status="UNASSESSABLE")),
        group_residuals=residuals, paired_group_changes=differences,
        bootstrap_replicates=2000, primary_margin=MARGIN, seed=SEED)


def verdict(assessment):
    if not assessment["support"]["passes"]:
        return "UNASSESSABLE_READABLE_ALLOCATION"
    statuses = [assessment["forms"][form]["primary"]["status"] for form in FORMS]
    if statuses == ["POSITIVE", "POSITIVE"]:
        return "READABLE_UNFAMILIAR_UNDERALLOCATION"
    if statuses == ["NEGATIVE", "NEGATIVE"]:
        return "READABLE_UNFAMILIAR_OVERALLOCATION"
    if statuses == ["EQUIVALENT", "EQUIVALENT"]:
        return "READABLE_ALLOCATION_WITHIN_MARGIN"
    return "OPEN_OR_MIXED_READABLE_ALLOCATION"
