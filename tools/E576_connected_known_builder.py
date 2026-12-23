"""Prospective overlap selection; the supplied inventory remains eight slots."""
import unicodedata
from tools.E468_unit_views import groups

def build_connected(source_words, codebooks):
    eligible=[];seen=set()
    for i,w in enumerate(source_words):
        unit=groups(w,'BASE_MARK')
        if w not in seen and len(unit)==2 and all(unicodedata.category(u[0]).startswith('L') for u in unit):seen.add(w);eligible.append(dict(source_occurrence_index=i,literal_word=w,units=unit))
    if not eligible:raise ValueError('No eligible seed; no fallback')
    chosen=[eligible[0]]
    while len(chosen)<4:
        used={u for row in chosen for u in row['units']}
        candidate=next((row for row in eligible if row not in chosen and set(row['units'])&used),None)
        if candidate is None:raise ValueError('No connected four-word extension; no fallback')
        chosen.append(candidate)
    labels=sorted({u for row in chosen for u in row['units']});assert len(labels)<=5
    words=[[labels.index(u) for u in row['units']] for row in chosen]
    cases=[];truth=[]
    for name,bindings in codebooks:
        key=dict(bindings)
        if set(key)!=set(range(8)) or len(set(key.values()))!=8 or any(not v or len(v)>7 or set(v)-set('01') for v in key.values()):raise ValueError('Exact registered eight-slot binary codebook required')
        raw=sorted({''.join(key[u] for u in word) for word in words[:3]});raw+=raw[:1]
        for count,arm in [(3,'THREE_WORD_LEXICON'),(4,'ADD_UNUSED_FOURTH')]:
            i=len(cases);cases.append(dict(case_id=i,encoder=name,arm=arm,plaintext_words=words[:count],observed_occurrences=raw,unit_inventory=list(range(8)),atom_alphabet=['0','1'],max_codeword_length=7))
            truth.append(dict(case_id=i,actual_key=bindings,codewords=list(key.values()),actual_source_candidates_by_raw={r:[w for w in words[:3] if ''.join(key[u] for u in w)==r] for r in sorted(set(raw))}))
    return dict(solver_inputs=cases,audit_truth=truth,selection=chosen,unit_labels=labels,unit_words=words,synthetic_unused_slots=list(range(len(labels),8)),unicode_version=unicodedata.unidata_version,no_new_training_text=True,no_normalization=True)
