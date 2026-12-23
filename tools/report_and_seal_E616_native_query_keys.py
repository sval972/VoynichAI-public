from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for n in ['preregistration','input_freeze','output_freeze','direction_metadata_amendment_v2']:bindings.update(load('data/metadata/E616_'+n+'.json')['bindings'])
verify_bindings(bindings)
for tag in ['E616_NATIVE_QUERY_PREPARATION_V2','E616_NATIVE_QUERY_ENUMERATION','E616_INDEPENDENT_NATIVE_QUERY_AUDIT']:check_guard(tag)
a=load('results/E616/v1/independent_native_query_key_audit.json');s=load('results/E616/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_key_sets_and_counts_complete'];profiles=a['map_profiles'];rows=[]
for name in ['P00','P01','P02','P03','P04','P05','P06']:
    d=profiles[name];rows.append('| '+name+' | '+str(d['ordinary'].get('POSSIBLE',0))+' | '+str(d['formal_UD'].get('POSSIBLE',0))+' | '+str(d['rendered'].get('SOME_RENDERED_UD_QUERY_KEYS',0))+' | '+str(d['partial_keys'])+' |')
report=Path('reports/E616_COMPLETE_NATIVE_QUERY_KEY_REPORT.md');assert not report.exists();report.write_text(f'''# E616: every conditional key before dictionary constraints

## Plain-language explanation

**Question.** Were the difficulties with our seven hypothetical six-word
readings caused by our limited dictionaries, or by the proposed readings and
letter rules themselves? A single failed or ambiguous key cannot settle that.

**Approach.** We removed the dictionary and the additional-word requirements,
then listed every rule compatible with the six proposed readings, within the
same fixed one/two-symbol model. We kept all 32 original transcription and
segmentation cases for each proposal and checked the list independently.

**Findings.** All 224 native cases and sixteen known controls finished. There
are 174 native partial keys and sixteen control keys. The Hebrew-vocabulary
proposal P01 has eight ordinary fits across its 32 cases; two cases have a
formal globally unambiguous code, but none has a globally unambiguous rendered
EVA partial code. A Latin-vocabulary proposal P06 has six cases whose rendered
partial codes are unambiguous. Earlier additional-word/dictionary checks
already rejected those P06 cases. None of these word lists is a translation.

**Critical limit.** Eight of sixteen known valid controls also become ambiguous
after rendering. Our source labels and their visible transcription spellings
carry different information. Rendered ambiguity cannot establish that the
physical writing was unreadable or that a language is wrong. Word boundaries,
context and a different writing mechanism may resolve ambiguity. Passing a
partial rendered check does not prove that all unused letters can be completed
without ambiguity.

**Next.** Finish the independent eighteen-observation test. Use these complete
key sets to explain exactly which conditions exclude each proposal, while
retaining ordinary contextual/ambiguous alternatives and representation limits.

## Complete bounded results

Each row has 32 source/decomposition cases. Columns count cases, except the
last column, which counts partial keys across those cases. Counts are correlated
structural outcomes, not language scores, posterior probabilities or independent
samples. Rendered candidates satisfy only a necessary partial-key condition.

| Fixed proposal | Ordinary possible | Formal-UD possible | Some rendered-UD partial key | All partial keys |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

The seven rows contain 88 ordinary-possible native cases and 136 ordinary
impossibilities. Sixteen native cases have constructive full formal-UD
extensions. Only six native cases have any rendered-UD partial key. The known
controls are sixteen ordinary/formal-UD positives, with eight rendered-positive
and eight rendered-nonUD partial keys. All 190 query keys are enumerated:
32 formal-UD partial keys and fourteen rendered-UD partial keys including
controls. Rendered aliases occur in {a['rendered_alias_partial_keys']} keys.

## Methods, source scope and independent audit

The E615 qualified engine binds exactly the units in each query set. It uses
the complete original 59/242-atom alphabets and original inventories; no source
transport, extra dictionary words, blind questions, new corpus or image input.
Unassigned units have P(D-s,M-s) unrestricted completions. These counts are not
UD counts. Every formal-UD partial key with sufficient unused query-absent atoms
has a saved full-key construction and P(F,M-s) fresh-singleton lower bound.

Rendered strings use the frozen .bit tables. REVERSED_UNITS cells reverse each
formal code before rendering; the plaintext-unit order is globally reversed
when interpreting an encoded word. UD of the codeword set is unchanged by
that global sequence reversal. Duplicate rendered strings are explicit aliases,
not silently deduplicated codewords. These are transcription-layer results,
with no new physical glyph or semantic inference.

The independent auditor generates all cut vectors per equation and relationally
joins compatible injective assignments. Every complete key set and unrestricted
count agrees. SP and the separate E569 product automaton agree on
{a['distinct_dual_UD_codeword_sets']} distinct partial/full/rendered codeword sets.
All sixteen known generating keys are contained. All eighteen available prior
ordinary native witness projections are contained, and both old native formal
positive questions remain possible. All five audit gates and fourteen fixtures
pass, with no resource censors. Producer body {s['seconds']:.6f} seconds;
independent audit body {a['seconds']:.6f} seconds, descriptive CPU timings.

Original preparation failed on a nested metadata direction lookup before any
enumeration. Its source, log, clean storage guard and fixtures remain in place;
the failed output directory is retained as `failed_preparation_v1`. The versioned
repair changes only that lookup/guard reference and preserves all equations,
caps, renderer rules and original sources. All subsequent guards are clean.

## What this establishes and does not

Observation: the complete conditional-key families, not selected first keys,
have the listed bounded structural properties. Inference: many failures can
be attributed to the hypothetical equations or rendering before a dictionary
is consulted. These predicates deliberately omit the eighteen OR groups and
dictionary, so a new query-only fit does not overturn any earlier negative.

Global UD is a separately stated strong property, not a universal requirement
for contextual human writing. Formal-UD positives are only atom-level
constructive fits. Rendered-UD positives are partial necessities, not complete
physical decipherments. No language, cipher family, actual word meaning,
unique reading, translation, or novelty has been established. No publication
or researcher contact occurred. The concurrent E611 outcomes were not used
to choose these cases or set the enumeration design.

Sources: [protocol](../experiments/E616_NATIVE_QUERY_KEYS_PROTOCOL.md),
[independent audit](../results/E616/v1/independent_native_query_key_audit.json),
[summary](../results/E616/v1/summary.json). Original versions/checksums retained.
''',encoding='utf8');dump(Path('results/E616/retention_validation.json'),dict(status='pass_all_conditional_native_query_keys',all_complete=True,questions=240,native=224,known=16,key_counts=a['key_counts'],no_dictionary_or_physical_decipherment_inference=True));print(seal('E616',report.as_posix(),'E616 all240conditional query families complete:174native/16control keys; P01eightordinary/twoformal cases, P06sixrenderedpartial candidates; known rendered ambiguity prevents physical inference.',['src/statistics/query_key_enumeration.py','tests/test_query_key_enumeration.py'],'All conditional native query keys and layered representation diagnostics; no dictionary, language or physical reading claim',bindings))
