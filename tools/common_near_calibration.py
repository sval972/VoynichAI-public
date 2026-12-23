"""Verbatim AST calibration functions, isolated from historical startup I/O."""
from collections import Counter
from math import isfinite
from types import SimpleNamespace
from src.statistics import vocabulary_tilt as model
from src.statistics import return_hurdle as hurdle
from src.statistics.factored_word_rows import FactoredWordRows
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory,ReuseKernel
from tools.internal_template_pure_helpers import LiteralMemory
from tools import prefix_near_study as qualified
previous=SimpleNamespace(base=qualified.old.base)
reference=SimpleNamespace(base=qualified.old.base)

def reserve_offset(records, prior, stock, compiled, audit=False, budget=lambda:None):
    totals = Counter()
    for record in records:
        totals[record["group"]] += len(record["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    events = []
    identities = []
    page = None
    for record in records:
        if record["page"] != page:
            rows = model.AuditWordRows(prior) if audit else model.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        for offset, word in enumerate(record["text"].split(" ")):
            kernel = model.WordKernel(rows, compiled, len(word), audit)
            events.append((kernel.log_known, kernel.log_unknown, word not in stock,
                           1/totals[record["group"]]))
            identities.append([record["page"], record["locus"], offset])
            rows.observe_word(word)
        budget()
    fitted = model.fit_offset(events)
    return dict(fitted, support=support, equal_group_word_denominators=dict(totals),
                before_target_events=[[known if isfinite(known) else None,
                                      unknown if isfinite(unknown) else None,label,weight]
                                     for known,unknown,label,weight in events],
                event_identity_sha256=previous.base.digest(identities),
                records_sha256=previous.base.digest(records))

def reserve_fit(records, fit, audit=False, budget=lambda: None):
    totals = Counter()
    for row in records:
        totals[row["group"]] += len(row["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    events, identities = [], []
    page = None
    for record in records:
        if record["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            memory = LiteralMemory() if audit else Memory()
            page = record["page"]
        rows.reset_context()
        words = record["text"].split(" ")
        for position, word in enumerate(words):
            fresh = FactoredVocabularyKernel(rows, fit["compiled"], len(word), audit)
            kernel = ReuseKernel(fresh, memory, fit["light_index"], audit, include_substitutions=False)
            parts = {unknown: hurdle.class_partition(kernel, unknown, audit)[:3]
                     for unknown, mass in enumerate((fresh.log_known, fresh.log_unknown)) if isfinite(mass)}
            unknown = int(word not in fit["stock"])
            pool, inside, outside = parts[unknown]
            events.append(dict(unknown=unknown, inside=float(inside[0]), outside=float(outside[0]),
                               seen=word in pool, weight=1/totals[record["group"]]))
            identities.append([record["locus"], position, unknown])
            rows.observe_word(word)
            memory.observe(word, position+1 < len(words))
        budget()
    fitted = hurdle.fit_event_offsets(events)
    return dict(support=support, classes=fitted, equal_group_word_denominators=dict(totals),
                records_sha256=reference.base.digest(records),
                event_identity_sha256=reference.base.digest(identities),
                events=[dict(row, inside=row["inside"] if isfinite(row["inside"]) else None,
                             outside=row["outside"] if isfinite(row["outside"]) else None) for row in events])
