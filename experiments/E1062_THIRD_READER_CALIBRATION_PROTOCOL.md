_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1062 — What a third reader identifies under explicit assumptions

23October2026 UTC. Register/localcommit before implementation/execution.

## Decision following E1061

E1061 showed that uncalibrated two-reader agreement does not identify physical
accuracy even with informative conditionally independent readers. OP013 remains
blank, no reviewer confirmed/contacted, and no study is open for collection. This
source-free prospective design check asks what *one additional reader* changes,
and which assumption still prevents treating agreement as physical truth.
It qualifies that study-design capability, not another generic cipher recovery.
No binary recoding, real response, six-form prevalence/accuracy, native unit,
independent human judgment or physical reference is created. E813 remains closed.

## Fixed constructed model and forecasts

T,R1,R2,R3 binary. 0<p=P(T=1)<1. Given T, assume the three Rj independent,
aj=P(Rj=1|T=1)>1/2 and fj=P(Rj=1|T=0)<1/2, with conditional probabilities in[0,1].
These are supplied mathematical premises, not claims about actual readers.

Enumerate exactly3645models: p in[1/4,1/3,1/2,2/3,3/4]; for each reader, a in
[2/3,3/4,5/6] and f in[1/6,1/4,1/3], a-major/f-minor order. Three reader types
form a lexicographic9^3grid inside each p. Retain all eight observed triple-cell
probabilities, original parameters and recovered parameters in complete ledgers.
Primary forecast: both independent exact algorithms recover all seven supplied
parameters in every model, with no tolerance, fitting, sampling or refitting.

A enumerates latent/triple outcomes, then inverts centered moments. Let mj be
reader means, cjk their covariance and t their third centered mixed moment.
For positive informative gaps dj=aj-fj, cjk=p(1-p)djdk and
t=p(1-p)(1-2p)d1d2d3. Let D=sqrt(t^2+4c12c13c23)>0. Then
p=(1-t/D)/2, d1=D/c23,d2=D/c13,d3=D/c12; fj=mj-p*dj,aj=fj+dj.

B independently builds the forward table by conditional prefix-distribution
expansion, then uses a2x2matrix pencil. With Mz[r1,r2]=P(R1=r1,R2=r2,R3=z),
eigenvectors give f1,a1. Recover p from the first marginal and reader2 from
A^-1*S. No producer imports or centered-moment inverse in B.
Exact Fraction arithmetic, independently coded rational square roots with integer
square checks. Zero covariance/determinant, non-rational square root, invalid
probabilities/orientation or failed reconstruction are explicit refusal/unsupported,
never epsilon regularization or a silently changed model. This rational-only
implementation is not a general estimator or a proof irrational models impossible.

## Fixed assumption counterexample

Original balanced model p=1/2, all aj=4/5,fj=1/5. Construct an alternative hidden
reference T'=R1 XOR Z, where Z is independent Bernoulli1/10. Retain the complete
16-cell joint(T',R1,R2,R3). The observed triple table must remain byte/rationally
identical, while actual accuracy under this alternative reference is
[9/10,161/250,161/250] instead of[4/5,4/5,4/5]. Each remains better than chance
with nonzero conditional errors. Forecast conditional covariance of R2,R3 given
each T' is nonzero (4329/62500). Thus unchanged observations need not identify
physical accuracy when conditional independence is not justified. This is an
observational countermodel, not a causal assertion about human readers.

## Qualification and preservation

Before actual: exact forward normalization/marginals, all three p-sign branches,
moment/matrix inverse agreement, deterministic allowed boundaries, uninformative/
singular/invalid/type/range/irrational-root refusals, reconstruction, all index
edges and complete-grid ordering; countermodel joint marginal/accuracy/covariance
Freeze code/spec/context/runtime and commit before completed launch/actual intent.
Workers60s each, expected<one minute CPU; all new artifacts<=128MiB including24MiB
reserve. No network/download/source or image view, GPU/install/Azure.

One whole authored ASCII summary<=4096B; exact original exec result retained before
display, no replay on truncation, exact receipt. Plain-language report with separate
analytic derivation and limitations, state/session milestone and local commits.
Shared rational/runtime/premises are limitations, not independent human evidence.
No study/collection/third-reader appointment/scoring rule is opened by this result.
Future real annotation may report repeatability and alternatives; accuracy claims
need justified calibration/reference/model assumptions. No requirement of perfect
segmentation follows. Preserve sources/checksums/uncertainty/separate witnesses/
frozen protocols/results/split-exposure logs/28partials/LFS/map/closed scopes.
No native/holdout feature/model/role change, E813regrade, contact/push/publication/
cloud/provision/reset. No language/key/meaning/translation/decipherment established.
