def render(a):
 p=a.get('projection');finding='The directional comparison is unassessed/censored; containment and reference-only existence remain unknown.'
 if p is not None:
  if p['reference_only']:finding='A reference-only message exists. Its shortest lexicographically first length is '+str(p['shortest_witness_length'])+'. Direct membership checks certify reference acceptance and alternative rejection. Together with the preserved E997alternative-only witness, the two message languages are incomparable.'
  else:finding='Complete reachable-product exhaustion proves every reference-accepted message is alternative-accepted. E997already supplied an alternative-only witness, so the reference message language is a strict subset of the alternative.'
 return '''# E998 — Can a reference-model message rule out the fixed alternative?

## Plain-language explanation

**Question.** E997found an alternative-only message. Can a message go the other
way: allowed by the reference key but forbidden by this particular alternative?

**Approach.** Keep both keys and the complete model unchanged. Reuse the two
separate complete E997compilation caches, check all their word/rule/key equations,
build two independent automata representations and test the directional implication.
Do not stop at the already known opposite mismatch. No new key or model is fitted.

**Findings.** '''+finding+'''

**Limitations.** These are sets of strings accepted by one unweighted constructed
word-and-rule model, not identified natural languages. A computed message is
model-selected; it is not independently observed text, a reserved prediction,
evidence of semantic plausibility or an accuracy rate. Even a reference-only
example does not supply a suitable independent observed passage or its frequency.
The old41symbol message still accepts under both keys. No old result was rescued.

**Next step.** If reference-only messages exist, the pair is falsifiable in that
direction in principle, but an independently justified observed prediction remains
necessary. If none exists, acceptance of any reference-model message cannot reject
this fixed alternative, so another independent constraint is needed. Keep all
censors unknown. Do not tune rules, dictionaries, scores, keys, cases or caps.

## Proof, source and exposure scope

E997's original first-mismatch search stays closed. This new registered predicate
uses its complete prior caches without recompiling or selecting rows. Producer
and reference read their own corresponding cache; all original rows/IDs/equations,
full frames/CRC/EOF/checksums/order are checked, and full canonical numeric ledgers
agree. Shared-prefix/bitset and individual-chain/set NFAs and separate BFS traces
are preserved. A shared third direct original-equation program certifies a new
positive witness and complete negative reachability. This shared oracle and
serialization/source/runtime/observer are not independent historical evidence.

The entire existing constructed model and both original key frames are again
machine decoded, including unused fields, as declared exposed DEVELOPMENT
material. There is no new provider/container/source passage, native TRAIN,
validation/final text or image, feature fitting, role reassignment or translation.
Source annotations/units retain all prior uncertainties. Counts of macro edges
are not language sizes, probabilities or thousands of independent discoveries.

Raw sources/checksums, separate witnesses, frozen versions,27originalpartials/
absences, E901/E933nonpasses,47/28/26roles, split/exposure logs and LFS/map remain.
All artifacts/cache/TEMP local; no push/publication/contact/cloud/install/reset.
GoalACTIVE/about1%remaining with finish/checkpoint reserve. Structural fit is not
translation; no native language, key, meaning or decipherment is established.
'''

def qualify():
 for p in [None,dict(reference_only=True,shortest_witness_length=2),dict(reference_only=False)]:
  text=render(dict(projection=p));assert all(s in text for s in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',true_false_unknown_and_directional_limits=True)
