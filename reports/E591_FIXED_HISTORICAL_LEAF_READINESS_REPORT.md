# E591 — Exact leaf files retained; strict full-dimension admission fails

Both preselected leaf-image requests complete successfully: 3,644,899 bytes for fol. 2r and 2,443,437 for 1r. Exact requested URIs, metadata identities, raw JPEGs, headers and hashes are preserved. No image variant or replacement source was requested.

The original header code stops on an optional frame attribute absent from these JPEG objects. Its original error receipts, code and P1=False audit remain. A separately frozen narrow recovery passes seven source-free JPEG fixtures and reads the same saved files, using no additional requests. The recovery reveals a real admission mismatch: delivered dimensions are 4000×3604 and 4000×2435, versus manifest canvas/body dimensions 8213×7400 and 11096×6756. Both are RGB, one-frame JPEGs with orientation 1. The original exact-dimension policy therefore still refuses both.

All acquisition/recovery/audit disk guards are clean. This is an API handling error followed by a source-rendering metadata mismatch, not a physical storage error. Original and recovery outcomes are preserved separately. A pinned-version Pillow documentation open was inaccessible; direct local fixture behavior, not that unavailable document, supports the narrow code repair.

P1 strict technical admission fails. No previews are admitted and no manual views occur; preview/readability judgments are NOT EVALUATED. The auditor's conditional preview-fidelity boolean is vacuous for zero admitted previews and must not be read as readiness. The [catalog metadata](https://digital.bodleian.ox.ac.uk/objects/2b276db3-7815-4ec3-b3a4-e3cdf7058621/) and [second record](https://digital.bodleian.ox.ac.uk/objects/f6e2a7fa-dba5-44fc-accb-3d376ea29106/) still identify the same fixed leaves; source identity is not silently replaced by a size assumption.

Next inspect the explicitly supplied image-service size metadata and separately qualify a delivered-rendering policy if justified. Such a policy must preserve full canvas coordinates, actual delivered pixels, documented scale and original strict refusal. Do not quietly substitute expected dimensions, request a prettier leaf or claim pixel identity with the manifest's larger coordinate plane. H012 remains without handwriting evidence; the native optical branch is unchanged.

## Plain-language explanation

**Question.** Can we obtain the exact two historical sample pages and verify the files before looking at their writing?

**Approach.** We downloaded only the two page images selected from metadata and checked their headers against the image-list dimensions.

**Findings.** Both files arrived. A programming mistake was repaired, but the delivered pictures are smaller than the listed canvas size, so they still fail our original strict check.

**Limitations.** We have not viewed their handwriting. The size mismatch may reflect how the library serves images; it does not test your visual clue or prove that the files show wrong leaves.

**Next step.** Verify the library's size policy and document any permitted scaled-image handling before viewing these same files.
