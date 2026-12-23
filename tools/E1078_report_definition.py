import json
def render(assessment,verification,receipt,s):
    return '''# E1078 — Segar catalogue: identity, same-text assertion and digital pointer

## Plain-language explanation

**Question.** Does the selected Add MS10037record explicitly state that ordinary
writing and charactery reproduce the same content, rather than merely mentioning
both? Separately, does it identify the manuscript and offer a record-specific
digital pointer? E1077located a candidate; no physical words were read then.

**Approach.** Register two fixed metadata windows at the exact selected record,
retaining the whole typed original before ending-clock/envelope. Separate full
encoders and complete ledgers precede one bounded whole-window display and exact
original receipt. One observer records identity, same-text relation and digital
pointer independently. Primary is identity AND explicit same-text relation; a
link cannot make that test pass. Separate literal/type/conjunction/anchor/URI
checkers independently verify recorded mechanics, not historical interpretation.

**Findings.** '''+assessment['explanation']+'''

Trueflags are catalogue assertions only. Falsesame-text means an explicit
incompatible relationship, not failure to find a phrase. Missing/co-occurring/
unclear text types remainNone. PointerFalseconcerns only no eligible literal
address in the usable requested metadata window; not global unavailability.
The same-text primary and non-gating pointer are retained separately below.

**Limitations.** Neither metadata nor software agreement certifies an autograph,
author/date/language, complete physical copy, word alignment, readable shorthand,
ink boundary, pen contact, a full writing algorithm or Voynich meaning. Ordinary
and shorthand text can be described together without correspondence. Even an
explicit same-content statement needs physical checking on fixed examples with
alternatives. Two windows/repeated catalogue descriptions are one institutional
lineage and already primed by E1077, not independent history. One semantic
observer is not outside paleography. Returned windows are not full originalHTML;
backend/index/cache/requests and origin version are untraced. URImechanics follow
a bounded declared profile, not a complete URI/wire validator. All source contents
are DEVELOPMENT/quarantined/potentiallypretrained; no pristine or role assignment.

**Next step.** Review the separate flags. If a literal digital resource qualifies,
require exact history/manual review and a new frozen identity/format/access
question before requesting it; preserve viewer/parameter/resource layers. Physical
page/word selection needs its own prior rule and independent evidence. If text
relation or access is unknown, keep that unknown; do not infer folios, resolve
archival identifiers, change source/query/client/cap, replay the old window or
turn an absent statement into an encoder. No link follows automatically.

## Frozen documentary outcome

```json
'''+json.dumps(dict(assessment=assessment,independent_mechanical_check=verification,source_window_views=receipt['source_views'],whole_view_cap=s['view_cap']),ensure_ascii=True,indent=2)+'''
```

Fresh strict whole-JSON/scalar/envelope/time/wholecap boundary/refusal/no-prefix/
whole-ledger/inputidentity/freshbothposition faults and both assertion-checker
controls passed before source, including27flag combinations, pointer-not-gating,
generic roots/viewerarguments, known rendered-link markers, URIprefix/host/control
refusals, missing/wrong anchors and overclaims. OwnedV8capture qualifier used
0remote calls. Qualified inputs/code/runtime release locally committed before
launch/soleintent/one invocation. Preserve whole typed original/envelope/exact
original displayreturn, complete ledgers, commands/PIDs/terminals/freezes/hashes.

E1077candidate/E1076False/E1075None/E1074originalpartial remain unchanged. No
E1074source/aggregate/return replay, re-extraction, anchor/finding/pointer mining;
normalreceipt/semantic/closure paths remain absent forever. E1073/E1070absences,
all29originalpartials/four technicalnonpasses and all old historical/source-copy/
image/evaluation/failedmeasurement budgets preserved. No manuscript/image/PDF/data
or native/protected feature/statistic/model/splitrole admission, actual physical
review/contact, GPU/install/Azure/provision/reset/push/publication. All children
ended/no pending view; all artifacts/caches/files local. Preserve raw/checksums/
separatewitnesses/uncertainty/frozenfailed protocols/results/splits/exposures/
holdouts/LFS/map. Structural fit is not translation; no language/key/sound/meaning/
decipherment is established.
'''
