# E223 — Shared-key one-versus-four-message information control

Prospective adaptive FIT control after E222's search and score failures. Can additional ciphertext under the same key improve recovery without changing model, starts or search budget? This is a genuinely changed information condition, not a repair to old source outcomes.

## Fixed sources, key construction and interface

Use exactly the first four natural E218 120-character known-answer messages per Latin/English language and their already retained four matched within-message shuffled versions. No new source paragraph, corpus, spelling, context fitting or native/CAL/FINAL exposure. Reuse E221 frozen Laplace-one trigram model, canonical23letters and opaque supplied-family/token-component/language assumptions.

For each language and replicate0..3, shuffle range23 using Random(integerSHA256('E223_hidden|'+language+'|'+replicate)) to create one plaintext-to-symbol assignment shared by all four natural and shuffled streams. SHORT supplies only the first120-character stream; POOLED supplies all four separate streams480characters. Do not create cross-message trigrams. Four permutations per source are algorithmic label controls on the same messages, not independent source texts.

Prepare32 opaque requests:2languages*4replicates*2kinds*2sizes. Request fields only request_id/language/streams. Separately stored solver starts are four literal bijections per request, identical across SHORT/POOLED and natural/shuffled within language/replicate. First start ranks symbol frequency in ONLY the first short message against true-language FIT letter frequency, with symbol/model-index tie rules. Three random starts use SHA256('E223_start|'+language+'|'+replicate+'|'+startnumber), startnumber1..3. Long text does not enter start design. RequestID=SHA256('E223_request|'+language+'|'+replicate+'|'+kind+'|'+size)[:24]. Audit-only ledger carries truth key, source pointers and expected streams, never read by primary solver.

## Frozen search and predictions

Each request has MATCHING and OTHER_LANGUAGE arms; all256restarts use strict steepest exact swap score, cap100 and old lexical/endpoint selection. No annealing, additional restarts, warm starts from E222, source syntax/words or selected seed. Total64arms; all trajectories and incomplete status retained.

Gates: matching POOLED natural character agreement>=90% separately both languages (16source-message evaluations per language, repeated by4key permutations); at least one exact pooled request (allfourmessages) per language; matchingPOOLED exceeds wrong-languagePOOLED each; matchingPOOLED exceeds matchingSHORT each; all256restarts converge. Joint requires all five. Report short and pooled full-request exactness, per-message exactness, observed-key accuracy, unused-symbol permutations, natural/shuffled, model controls and truth-score categories separately. No native reading or fresh heldout claim. Differences are within fixed matched keys/starts, but lengths/source samples and extrainformation differ by design.

## Correctness, execution and next decision

Twenty kernel fixtures plus six interface/seed/boundary fixtures before registration and audit. Independently recreate source selection, key/start seeds and every request/ledger, then shared-qualified full best-step replay plus independent literal scores for all accepted trajectory points and every253finalneighbor. Report shared primitive limits; model/source weights already qualified E221.

CPU expected5–15minutes primary and5–15audit, <100MB; one-hour per-phase cap/incomplete markers and saved each arm, storage-event guard. Notify extendedrun before launch. Register full source/code/protocol/localcommit before request generation or outcomes. Preserve negatives/old failures/seals. Report plain-language section. No GPU/Azure/reset/native/CAL/FINAL/publication/contact. Further optimizer or model changes separately registered.
