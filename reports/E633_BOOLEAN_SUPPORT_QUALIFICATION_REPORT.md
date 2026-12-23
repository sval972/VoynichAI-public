# E633: exact Boolean choices for shared writing rules

## Plain-language explanation

**Question.** Can a different solver representation enforce the same writing-rule
constraints and potentially handle cases the current search cannot finish?

**Approach.** Represent each possible unit/code pairing as a yes/no choice.
Each unit gets at most one code, each code at most one owner, and every observed
group needs one supported word alignment. Units unused by those alignments
can be filled later from the original allowed code space.

**Finding.** All69,792artificial cases match independent known answers:
54,805possible/14,987impossible/zero unresolved. Every returned partial rule and
its unrestricted completion count passes independent checks. Thirteen new
scientific fixtures pass. The pinned solver runtime is unchanged and verified.

**Limits.** This qualifies correctness, not real-case performance. No control
or manuscript table is searched here. A possible partial rule does not identify
a language, word meaning, readable code or translation. The formulation uses
standard Boolean/cardinality constraints; no general algorithm novelty is claimed.

**Next.** Register a table-only blind replay at both18and42groups, controls
first. Keep previous answers out of fresh search inputs and preserve censors.

## Exactness and original capacity

Selected row literals define an injective partial key. OriginalD>=M ensures
unused units can be assigned distinct remaining literal codewords. They need
no mandatory Boolean choice. Projecting onto the base and one selected row per
group removes incidental model assignments. D<M is independently impossible.
This does not replace the global alphabet by observed codes and does not
establish a full-key-count isomorphism with Boolean models. Counts remain
P(D-s,M-s), unrestricted rather than UD counts.

The independent audit retains E618's exhaustive two/three-unit full-key and
large planted/contradictory oracles, with only source-bound path/fixture-count
substitutions. It imports neither solver engine. All54,805positive cylinders
and all14,987negative outcomes agree. Fixtures additionally cover empty rows
and factors, duplicate provenance, base ownership, original58,806-code capacity,
L1/L2, malformed inputs and size caps returning UNSUPPORTED rather than negative.

Producer body 223.476132s; independent audit 6.808837s,
descriptive only. Both terminal storage guards are clean. Formula size, compile,
check and resource limits remain explicit; this qualification produces no
native inference. No source/vocabulary/code-bound change, protected/image
exposure, GPU/Azure, publication/contact or decipherment claim.

Sources: [protocol](../experiments/E633_BOOLEAN_SUPPORT_QUALIFICATION_PROTOCOL.md),
audit,
runtime.
