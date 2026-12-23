def render(a):
 p=a['projection'];text='''# E1001 — Distinct-message overlap of the two fixed control keys

## Plain-language explanation

**Question.** At the original 41-symbol passage length, how many different
messages would fit both saved keys, just one key, or neither key?

**Approach.** Keep the model, keys, vocabulary, rules and original cached graphs
unchanged. Two separate automata and exact integer algorithms count distinct
label strings. Each string counts once even if it has many word/rule readings.
Check every cache equation and source frame; compare complete numeric ledgers.
Do not generate or display a new example message or fit any key or score.

**Findings.** '''
 if p is None:text+='The registered 41-symbol count is UNKNOWN. No final counts, overlap fractions or primary conclusion are supplied. '+a['P1']+'.'
 else:
  c=p['final_counts'];text+='Exact distinct-string counts at length41: both '+str(c['both'])+', reference only '+str(c['reference_only'])+', alternative only '+str(c['alternative_only'])+', neither '+str(c['neither'])+'. The registered two-one-sided-sets criterion is '+str(a['prediction_pass'])+'.'
 text+='''

**Limitations.** Uniform distinct strings at one fixed length are a mathematical
reference measure, not natural-language frequency, probability of an intended
reading, human writing, a future observation or native Voynich accuracy. The
model is the same exposed constructed control. Its old passage fits both keys;
that ambiguity is unchanged. Software agreement on one source is not independent
historical or linguistic evidence. A resource censor means unknown, not absence
or a numerical bound on overlap. Earlier completed rows cannot substitute for41.

**Next step.** Preserve the fixed-length outcome and all resource limits. Do not
increase budgets, select a shorter length, rescore keys, tune rules/dictionaries
or search for another example. E751 still requires an independently justified
observed or physical constraint. No such constraint or native decipherment has
been established by these formal diagnostics.

## Verification, scope and preservation

Owned random/explicit epsilon graphs were compared with exhaustive distinct
strings and an independent third membership procedure, including duplicate
derivations, epsilon cycles, label permutations, large integers and explicit
censors. Both-position process faults, censors, projection and full-ledger
missing/mutation controls passed. Original qualification v1failed because its
owned all-words fixture had two labels while requesting17; prospective v2fixed
only that fixture. Original script/log/guard and absent original result remain;
both scientific algorithms were unchanged. No actual input was used in repair.

Separate existing readers revalidate all original model/key certificates and
cached graph equations. Both actors share source provenance, JSON/gzip/hash/time
runtime, serialization and observer. Counts are not paths or independent texts;
the selected runtime snapshot is not a full module-execution attestation.

No source acquisition, native text/image, holdout, new model/key, message example,
feature fitting or role reassignment. Original E997/E998traces/results, E999/E1000
closed locator branch, uncertainty, raw checksums, separate caches, all27original
partials/absences, 47/28/26roles/exclusions/exposures, LFS and commit map persist.
All artifacts/TEMP local; no push/publication/contact/cloud/install/reset. No
language, cipher family, key, meaning or decipherment is established.
'''
 return text
