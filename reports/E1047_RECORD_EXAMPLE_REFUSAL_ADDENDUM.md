# E1047 — Exact prose eligibility refusal

## Plain-language explanation

**Question.** Can we read this cached companion as documentation while keeping
record examples outside its declared scope?

**Approach.** Two byte guards checked the two preserved copies before decoding.
The protocol required refusing the entire document if a recognized example occurred.

**Finding.** Both guards returned REFUSED_RECORD_EXAMPLE on the same11793bytes,
SHA2568db9c52ba48511134a6ca18c18e656e359af2d6b25a74505f46aa69901d75729.
No source text was decoded or viewed. All three documentary assertions and their
conjunction are None. This does not mean the collection lacks documentation,
or that the detected example is an actual protected TEST record.

**Limitations.** A declared byte shape is sufficient for conservative refusal;
it does not establish the source example's identity or physical authenticity.
The aggregate's fixed footer says "One semantic observer" as a description of
the eligible branch. Its machine fields correctly record zero semantic observers
for this refused run. No observer assessed the source here. The original footer,
report, aggregate and seal are preserved unchanged.

**Next step.** Close this prose role. No example removal, prefix/tail, alternate
codec, larger cap, copy, classifier refit or TEST opening. Select a separate
question supported by admitted evidence. Nothing here supplies a manuscript
language, key, reading or decipherment.
