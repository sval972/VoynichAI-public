# E1432 — Do separate neighbors support cross-form gallows prediction?

Cycle 72 block 2. E1431's exact neighbor-pair model did not
establish transfer. It estimates an association for each exact
pair, leaving many sparse contexts. A component can retain
separate left and right preferences across forms even when the
pair law transfers poorly. Test one fixed factorization. Park
other context encodings and new acquisition.

Use E1431's exact target panel, grouped parser, masked neighbors,
line roles, folds and matched donor samples. Rebuild the joint
context tables and sum each over the opposite neighbor to
obtain left and right tables. Compute each side's eight-event
smoothed ratio to its donor identity marginal as in E1431.
Multiply the left and right ratios and the original target
marginal, then normalize over f, k, p, t. OWN and CROSS take
both ratios from the matching or opposite form. MARGINAL remains
unchanged. The product can double-count correlated neighbors.
No smoothing, ranking, context or population search.

Require and verify E1431's exact original support gate. Verify
the old per-target scores from its numeric archive. Report
the new transfer and form-specific decisions using E1431's
thresholds. Also report separable minus joint CROSS gain
descriptively. Equal-group bits per target, 2,000 paired
resamples, seeds 1432000 through 1432003 in view then form
order, E1416 near-zero rule. The test concerns a conditional
transcription model, without a physical or reading implication.

Four exact E1165 frame and two E1431 numeric TRAIN passes.
E1404 history and E1165/E1431 records establish reuse.
Use independently rebuilt matched tables, floating versus
rational ratios, and test factorization, conservation, unseen
contexts and normalization on owned examples. 90 seconds and
4 MiB per archive. No raw, protected, image, annotation or
external access. Preserve failures and retire unused passes.
