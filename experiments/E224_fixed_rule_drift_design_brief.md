# E224 prospective design — fixed rules versus changing marginals

Not registered or executed. Follows LR014 abstract-only dynamic-text review, not a replication or allegation about unavailable full methods. Distinct source-free mechanism control; no rescue/tuning of closed copying models or native statistics.

Question: can a fixed reversible code and time-homogeneous latent-state rule coexist with a connected similar-word graph, positive frequency-degree association and gradual marginal/character-use changes? Distinguish fixed encoding/transition parameters, evolving state and stationary distributions. No current paper-derived fitted values.

Candidate generated model before registration:

- Five lossless opaque payload labels0..4 encode as fixed length3 words aaa/aab/aba/abb/bbb. Fixed code/inverse, all781 label packets of lengths0..4 independently roundtrip. These labels are recoverable content, not natural-language meanings or historical words.
- Population word graph has one-substitution edges, degree vector2,2,2,3,1 and is connected. Production Hamming-one; verifier independently full edit distance. Finite sample presence need not equal population graph.
- Two latent topics use fixed transitions [[3/4,1/4],[1/8,7/8]], irreducible time-homogeneous. Topic0 emits code labels with probabilities[4,4,4,6,2]/20; topic1[3,4,5,6,2]/20. Neither code, grammar, transition nor emission parameter changes with time.
- Initial topic0 vs stationary initial distribution[1/3,2/3] is a predeclared control. Under topic0 initial, probability of topic1 at stepn is 2/3*(1-(5/8)^n), gradually increasing. Population probability aaa=1/5-p1/20, aba=1/5+p1/20; expected b count per codeword=13/10+p1/20. Stationary control constant.
- Covariance(degree,population word frequency)=1/25, degree variance2/5, frequency variance1/250+2*(p1/20)^2/5. Squared Pearson correlation=1/(1+p1^2/4)>=9/10, independent of dynamic drift; exact rational squared value avoids square-root precision. Also compute expected pooled prefix frequencies, replacing p1 by its average over n0..N-1.
- Both alphabet relabelings a/b retain graph/statistics. Fixed n0..12,100,1000 and prefixN1..12,100,1000, both initials, both relabelings. Full hidden-state path enumeration throughn12 independently checks marginals; longcases recurrence independently checks closed forms. Never enumerate large whole-text paths or claim finite-corpus significance from expected frequencies.

Proposed gates before registration: exact lossless packets; graph connectivity/degree/relabeling; fixed rows/code and exact path/recurrence agreement; strict drift for nonstationary initial and none for stationary; positive covariance/correlation bound; exact prefix moments. Twelve or more scientific fixtures including malformed probability/code validation. CPU small, <10MB, phasecap1200seconds, storage guard. Freeze code/protocol/input hashes, fixtures/local commit before generated grid results. Plain-language report will explain this only shows coexistence under a constructed example, not a Voynich production process or refutation of unexamined article methods.
