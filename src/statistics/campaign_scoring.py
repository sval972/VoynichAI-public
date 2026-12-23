"""Tournament score aggregation and the four-comparison decision at 7a0924a8a7."""
from collections import Counter
from dataclasses import dataclass
from math import fsum, isfinite
from statistics import mean


FULL = ((13,14,15),(16,17,18),(19,20,21),(22,23,24,25,26,27))
REDUCED = ((13,14,15),(16,17,18),(26,27))


def joint_distance(discrepancies, scales, domains):
    """Distances and matched known-control scales are fixed before the challenge."""
    if domains not in (FULL, REDUCED):
        raise ValueError("Unregistered domains")
    domain_means = []
    for domain in domains:
        values = []
        for metric in domain:
            delta, scale = discrepancies.get(metric), scales.get(metric)
            if delta is None or scale is None or not isfinite(delta) or not isfinite(scale) or delta < 0 or scale <= 0:
                return None
            values.append(delta / scale)
        domain_means.append(fsum(values) / len(values))
    return mean(domain_means)


def calibration_counts(trials, roster):
    """One row per concealed text with the present and omitted-family decisions."""
    counts = {}
    identifiers = set()
    if len(set(roster)) != len(roster) or not roster:
        raise ValueError("Invalid roster")
    for family in roster:
        counts[family] = dict(total=0, unique_correct=0, false_admissions=0, confusion=Counter())
    for identifier, truth, present, omitted in trials:
        if identifier in identifiers or truth not in counts:
            raise ValueError("Duplicate trial or unknown truth")
        identifiers.add(identifier)
        for accepted, permitted in [(present,set(roster)),(omitted,set(roster)-{truth})]:
            if len(accepted) != len(set(accepted)) or set(accepted) - permitted:
                raise ValueError("Invalid assignment")
        row = counts[truth]
        row["total"] += 1
        row["unique_correct"] += list(present) == [truth]
        row["false_admissions"] += bool(omitted)
        row["confusion"][tuple(sorted(present))] += 1
    for row in counts.values():
        if row["total"] != 10:
            raise ValueError("Exactly ten trials per family required")
        row["pass"] = row["unique_correct"] >= 8 and row["false_admissions"] <= 1
    return counts


@dataclass(frozen=True)
class Comparison:
    calibrated: bool
    supported: bool
    adequate: frozenset
    # Each ordered pair is a demonstrated advantage beyond the frozen margin.
    wins: frozenset


def decision(roster, full, reduced):
    names = frozenset(roster)
    if len(names) < 2 or set(full) != {"ZL","IT"} or set(reduced) != set(full):
        raise ValueError("Two readings and at least two rivals required")
    for comp in (*full.values(), *reduced.values()):
        if comp.adequate - names or any(a not in names or b not in names or a == b or
                                       (b,a) in comp.wins for a,b in comp.wins):
            raise ValueError("Inconsistent comparison")
    def leaders(comp):
        if not (comp.calibrated and comp.supported):
            return set()
        return {a for a in comp.adequate if all((a,b) in comp.wins for b in names-{a})}
    common = leaders(full["ZL"]) & leaders(full["IT"])
    if len(common) != 1:
        return dict(full_leader=None, choice=None, sensitivity={})
    leader, = common
    sensitivity = {}
    for reading, comp in reduced.items():
        if not comp.calibrated or not comp.supported:
            result = "unassessable"
        elif leader not in comp.adequate or any((b,leader) in comp.wins for b in names-{leader}):
            result = "contrary"
        elif leader in leaders(comp):
            result = "retained"
        else:
            result = "tie"
        sensitivity[reading] = result
    return dict(full_leader=leader, choice=None if "contrary" in sensitivity.values() else leader,
                sensitivity=sensitivity)
