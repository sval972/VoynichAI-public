# E154: Frozen new-picture transport remains far below reading readiness

2026-10-02. [Frozen protocol](../experiments/E154_source2_transport_protocol_v1.md), source exposure, acquisition, whole-line contract, metrics, [verification](../results/E154/v1/validation.json).

## Frozen comparison

The exact second image was acquired in two bounded normal-TLS ZIP range requests, with original filename, size/CRC and Content-Range checked. E083 sources and original acquisition history remain unchanged. The 3561x5163 frame agrees with the ALTO header. All50source polygons are valid/contained; all34text-eligible whole lines pass unchanged feature/CTC feasibility. Sixteen complete marked rows remain excluded; no editorial symbols or text were repaired.

The final E153model and feature rules were pinned before the first request. Programmatic inference completed before any visual display or inspection. No source2training or model selection occurred. All272outputs were saved within64.43seconds; acquisition plus artifacts total about6.10MB.

Paired beam32 has554edits/681target characters (CER0.813510), versus589/681 (0.864905) for the mispaired arm. Thus the registered modest image-pair comparison passes by35edits, and all matched software blanks remain empty. The stronger readiness marker (CER<=.50) fails, with zero exact lines. Passing a weak control must not be described as reading success.

| Model | Decoder | Input | Emitted characters | Edits / target characters | CER | Correct lines |
|---|---|---|---:|---:|---:|---:|
| paired | greedy | source2_transport | 330 | 557 / 681 | 0.817915 | 0 |
| paired | greedy | matched_software_blank | 0 | 0 / 0 | undefined | 34 |
| paired | beam32 | source2_transport | 331 | 554 / 681 | 0.813510 | 0 |
| paired | beam32 | matched_software_blank | 0 | 0 / 0 | undefined | 34 |
| mispaired | greedy | source2_transport | 286 | 592 / 681 | 0.869310 | 0 |
| mispaired | greedy | matched_software_blank | 0 | 0 / 0 | undefined | 34 |
| mispaired | beam32 | source2_transport | 285 | 589 / 681 | 0.864905 | 0 |
| mispaired | beam32 | matched_software_blank | 0 | 0 / 0 | undefined | 34 |

## What the comparison supports

The practice-page rate was141/671=.210134; these source scopes differ and no paired statistical significance or error decomposition is implied by subtracting rates. The new picture is substantially harder for this small one-page-trained system. Different shapes, ink/background, layout, export choices or limited training could contribute; none is isolated causally here.

The paired model emits only331characters for681reference characters. Target-sequence CTC loss per character is7.818455for paired versus7.477221for mispaired, reversing the edit-score ranking. Probability fit and selected-string edit accuracy are distinct; these model probabilities are not calibrated confidence or semantic evidence.

Source contours still share48,841pixels across46positive candidate pairs, with maximum coverage2. Every baseline again has one outside vertex. Source masks are qualified support, not proven glyph ownership. Software blanks do not test real paper texture, unrelated writing or unknown symbols.

Both images belong to different catalogue shelfmarks, with shared Ashkenazi/Biblical/category metadata and author-training designations; dates are unspecified. The source2XML text was already exposed in E083/E100. This is frozen new-pixel transport, not pristine text/author/scribe/population validation. BiblIA policy/rights gates from E099 remain unresolved; no publication or redistribution rights upgrade is inferred. Final26native test groups remain closed.

## Independent verification and next step

The verifier reconstructs the ZIP member with independent struct/deflate/CRC checks, source DOM/eligibility, all50pixel-center masks by ray parity,34feature matrices by explicit band/context loops, all272outputs, eight aggregates and exact selected/target sequence probabilities. Mathematical fixtures include72tests. A first exact float feature comparison failed because mean reduction order differs; that attempt is preserved. Independent means must agree within5e-15absolute, while source raster/mask bytes remain exact. No frozen data/model/results were changed. The maximum independent feature difference is1.11e-16; all9,657prior hashes pass.

Next diagnose fixed greedy ordering and output-length behavior on both already exposed pages. This is exploratory mechanism analysis; it cannot retroactively improve or rescue E154. Do not tune this reader on the second page or open native test data.

## Plain-language explanation

We locked the reader after it practiced on one known-language page, then gave it a different manuscript picture. We also tested the deliberately wrong-label model and empty inputs using the same fixed rules.

The reader needs about 81 character edits per 100 reference characters on the new picture. The wrong-label control needs about 86, so correct pairing still helps a little. But no full line is correct, and performance is much worse than the 21 edits per 100 characters on its practice page. Empty inputs still produce empty answers.

This tells us that our improved practice score was not enough to build a dependable reader. The system may be recognizing some page-specific patterns. It also produces much shorter strings than the references. Next we will check whether it is using letter order and where those length failures arise. This is a research-tool result, not a Voynich translation.
