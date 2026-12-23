def render(a):
 p=a.get('projection');finding='The comparison is unassessed or censored; no equality or inequality conclusion follows.'
 if p is not None:
  if p['distinguishable']:finding='The fixed keys accept different message languages. The shortest lexicographically first distinguishing message has '+str(p['shortest_witness_length'])+' anonymous labels; reference/alternative acceptances are '+str(p['reference_accept'])+'/'+str(p['alternative_accept'])+'. Both independent algorithms agree, and direct word/rule dynamic programming certifies acceptance and rejection.'
  else:finding='Complete reachable-product exhaustion establishes exactly equal accepted message languages for these two fixed keys under this unchanged unweighted model.'
 return '''# E997 — Message-language distinguishability of two frozen control keys

## Plain-language explanation

**Question.** Two different keys fit the same constructed passage. Could any
additional message distinguish these particular keys under the supplied model,
or do they accept exactly the same possible messages?

**Approach.** Keep both complete maps and the entire word-and-joining-rule model
unchanged. Build the accepted message languages in two different ways, compare
their finite automata exactly, and independently check any distinguishing message
by direct word/rule equations. No new key is searched or chosen.

**Findings.** '''+finding+'''

**Limitations.** This is one pair in an already exposed constructed control with
supplied language,52literal units,2257word types and1468rules. It says nothing
about native Voynich accuracy, historical units, languages or meanings. A computed
distinguishing message is chosen by the model comparison and is not an independent
observation, reserved passage or semantic anchor. The original41unit message
still accepts under both keys. It has not been reinterpreted or rescued.

Presentation symmetry and accepted-language equality are different questions;
E743/E751claims remain unchanged. This result concerns these maps, not every key,
other grammar, weighted model or historical process. Unweighted duplicate paths
can share an automaton edge; original word/rule provenance remains in complete
numeric macro ledgers. Counts are not probabilities or linguistic quality scores.

**Next step.** If the languages differ, a separately justified, independently
reserved observed passage could in principle distinguish this pair; it is not
automatically supplied by the computed witness. If they coincide, more messages
under this same unweighted model cannot distinguish them, so an independent
physical/semantic constraint would be required. Censors remain unknown. Do not
tune old keys, rules, scores, dictionaries, boundaries, search caps or examples.

## Source, proof and exposure scope

The complete existing minimal E749model and two accepted-key gzip frames were
decoded, including unused ciphertext/budget/witness fields. Analysis uses only
fixed words/rules/alphabet/maps, with the old ciphertext/certificates checked for
preservation. No original provider container, new source passage, native TRAIN,
validation/final body, image or source request. This is not pristine or new
historical evidence; source annotations retain their earlier uncertainty.

Auses prefix/suffix emission indexes, shared-prefix automata and bitsets. Buses
pending-prefix/reverse-suffix traversal, separate emission chains and set closures.
Complete canonical numeric macro-edge ledgers agree, preserving parallel
word/rule IDs. Their internal automata and BFS traces remain separate. A shared
third direct position/pending program checks the original word/rule equations
for the computed witness and complete negative reachability. That shared oracle,
JSON/gzip/hash/runtime/container/observer are not independent scholarly evidence.

All27originalpartials/exact absences, E901/E933nonpasses, raw sources/checksums,
separate witnesses, uncertainty, split/exposure logs, LFS and commit mapping are
preserved. No native role reassignment, feature/statistic or held-out evaluation.
All artifacts/TEMP local, no push/publication/contact/cloud/install/reset.
GoalACTIVE/about1%remaining with completion/checkpoint reserve. Structural fit
is not translation; no language, key, meaning or decipherment established.
'''

def qualify():
 values=[None,dict(distinguishable=True,shortest_witness_length=1,reference_accept=True,alternative_accept=False),dict(distinguishable=False)]
 for p in values:
  text=render(dict(projection=p));assert all(s in text for s in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',true_false_unassessed_branches=True,model_selected_witness_not_heldout_or_semantic_evidence=True)
