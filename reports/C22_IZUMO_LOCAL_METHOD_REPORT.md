# Izumo shelf and tablet mechanism from the supplied PDF

3 November 2026. Cycle 22 block 5. Printed identity verified. Exact inventory
and schedule are documented dependencies of the fitted reconstruction.

## Plain-language account

The question was whether the paper gives enough detail to reproduce its material
generator. I compared the extracted text of the supplied twelve-page PDF with
rendered pages for the identity, rules, and benchmark claims. The procedure
draws a tablet from a compartment indexed by the last two states. A tablet gives
the next character and a number. The current word ends when its length reaches
or exceeds that number. The tablet goes back into its compartment.

The paper specifies the procedure and the paragraph-start stock. It puts the
430 main inventory rows, the line schedule, and verification files in an author
repository. The reported fit uses the same material that supplied the inventory
and line schedule. The paper's own length-conditioned bigram and trigram controls
match or exceed the shelf on whole-word attestation. The next step is to check
the named repository for the exact inventory and schedule and assess a comparison
that isolates the effect of the stopping rule.

## Observations and consequence

- PDF pages 1–3 identify Takashi Izumo, the 24 × 24 proof of concept, the August
  2026 reproducibility release, and ZL3b dated 13 May 2025. The printed title
  matches the catalogue. The supplied file is the edition under review.
- Sections 3.1–3.5 on pages 5–7 specify the two-state compartment, multiplicity
  weights, sampling with replacement, stopping after emission at word age
  \(k\) when threshold \(n\le k\), carry of the last glyph at an ordinary word
  boundary, neutral line restart, and paragraph START. The observed schedule
  supplies the target number of words per line. The paragraph START stock is
  six k, one f, and one p, each with threshold 8. The main stock has 600 tablets.
- Pages 6 and 11 explicitly assign the inventory, 40-line schedule and full
  inputs to the canonical machine-readable package. A complete source example
  and exact inventory cannot be reconstructed from the printed totals. The
  original budget optimizer is reported lost. Exact reproduction from this
  PDF alone remains unassessed pending the package.
- Sections 3.6–3.9 and 4 on pages 7–10 distinguish fitted results, controls,
  reachability, and the conditional layout. The reported full inventory has
  414 reachable rows and 584 reachable tablets. These are verification targets
  for a future independent implementation. Reported whole-manuscript attestation
  is a documentary exposure and is quarantined from local feature design.

One direct consequence of the written rule is a length-dependent restriction.
In an ordinary compartment \(s\), conditional on its emitted glyph \(c\), the
probability of ending the word at age \(k\) is the fraction of the \(c\) tablets
whose threshold is at most \(k\). This is nondecreasing with age for a fixed
compartment and glyph. The distribution of the emitted glyph given the
compartment is constant across ages. These statements describe the one-step law
before any conditioning on future layout or text. A context-only model has a
constant hazard within a matched cell. A more general duration model can permit
both directions. This comparison can separate stopping laws while a digital
sampler with the same hazard is observationally equivalent to the shelf.

## Intake records

Original PDF 128,246 bytes, SHA256
`0f5426e719975dd5b22c3416854f24d383dd413accaf7350371f8d0585e151c0`.
One extraction of all twelve pages produced 33,770 UTF-8 bytes, SHA256
`c345f2a869b4d8454d7e58cefa1ab6f36bb8f2409d93fcff4ed3cab691bc4d30`.
One Poppler render produced twelve full pages at 144 dpi, 4,035,221 bytes.
Visual comparison covered pages 1 and 5–11. One reader reviewed both
representations. The original PDF and extraction are retained locally under
`data/raw/external_methods/C22_Izumo/`. The remote failures remain separate
documentary records. Both local body passes are closed.
