from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
a=read('results/E993/v1/independent_audit.json');old=read('results/E991/v1/independent_audit.json');assert a['P0']==old['P0']=='PASS_SCOPED_PROVENANCE'and read('results/E993/v1/reading/return.json')['status']=='COMPLETE'
p=a['projection'];o=old['projection'];q=p['bound_by_class']['marked_changed'];v=o['changed_cost']
for key in ['records','accepted','excluded','classes','marked_spans']:assert p[key]==o[key],key
for key in ['complete','censored']:assert q[key]==v[key]
for new,previous in [('reference_global_sum','global_cost_sum'),('reference_span_sum','span_cost_sum'),('original_compatible','compatible'),('original_incompatible','incompatible')]:assert q[new]==v[previous]
assert p['input_frames'][:2]==o['input_frames']and p['input_frames'][2]['decoded_SHA256']==o['ledger']['decoded_SHA256']and p['input_frames'][2]['decoded_bytes']==o['ledger']['decoded_bytes']
write('data/metadata/E993_E991_invariant_check.json',dict(utc=now(),status='PASS',original_final_SHA256=sha('results/E991/v1/independent_audit.json'),new_final_SHA256=sha('results/E993/v1/independent_audit.json'),source_frames_counts_old_numeric_ledger_decoded_identity_and_changed_cost_totals_preserved=True,metadata_only_no_new_source_or_DP=True))
count=q['length_sufficient']+q['histogram_only_sufficient'];text='''# E993 — Interpreting the count certificate without dismissing order

22October2026 UTC. Additive explanation of the original COMPLETE aggregate;
frozen protocol/costs/source/ledgers/report remain unchanged. No source re-read.

## Plain-language explanation

**Question.** How much does E991's perfect cost compatibility establish?

**Approach.** Interpret the saved count-bound diagnostic and compare its source
frames and original cost totals with the completed E991final. Separate a
mathematical consequence of supplied annotations from additional order cost.

**Findings.** '''+str(count)+'of'+str(q['records'])+' changed accepted occurrences have sufficient bounds: '+str(q['length_sufficient'])+'by length alone and '+str(q['histogram_only_sufficient'])+'requiring character totals. Another'+str(q['not_certified'])+'are not certified by these two bounds; '+str(q['censored'])+'retain unassessed costs. Additional literal ordering cost is positive in'+str(q['order_positive_records'])+'records, with summed gap'+str(q['order_gap_sum'])+'''.

Identical outside characters cancel from the count bound, even when interleaved
with markers. For each character, min(O+A,O+B)=O+min(A,B), where Ocounts all
unchanged outside text and A/Bcount the two concatenated marked texts. The
common outside length also cancels from max(n,m). This is a general arithmetic
identity, not another source experiment or a shuffled-word result.

**Limitations.** The supplied annotation path still gives an ORDERED upper
bound. Squeezing it with a count lower bound does not show order irrelevant.
Uncertified records are not necessarily incompatible, wrong, meaningful or
uncertifiable by another method. E991'scompatible paths remain valid and
E992'smandatory endpoint results remain intact. The diagnostic measures the
strength of cost equality, not the correctness of physical or semantic reading.
Reused annotations/words/source/runtime are dependent development evidence.
No language/key/sound/meaning/decipherment or native admission is established.

**Next step.** Close this finite count diagnostic without another bound/cost/
threshold/subset grid. Synthesize the completed alignment/annotation evidence
with its provenance gates; pursue a distinct independently supported physical,
historical or semantic constraint before proposing a manuscript reading.
'''
path='reports/E993_COUNT_CERTIFICATE_INTERPRETATION_ADDENDUM.md';(R/path).open('xb').write(text.encode())
write('data/metadata/E993_interpretation_receipt.json',dict(utc=now(),report=path,report_SHA256=sha(path),helper_SHA256=sha('tools/record_E993_interpretation_OP.py'),source_final_SHA256=sha('results/E993/v1/independent_audit.json'),original_report_and_results_unchanged=True,plain_language_five_sections=True))
print('E993 interpretation and E991source/cost invariants preserved; no new source decode, bound experiment or edit search.')
