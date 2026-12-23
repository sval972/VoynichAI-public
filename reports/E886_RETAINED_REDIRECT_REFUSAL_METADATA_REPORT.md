# E886 — Retained redirect-refusal diagnosis

19 October2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE;RETAINED_REDIRECT_REFUSAL_DIAGNOSIS_AGREES.

## Plain-language explanation

**Question.** Why did the fixed acquisition stop after the first redirect,
before downloading model bytes?

**Approach.** We read only the two already retained metadata files: a JSON
representation of parsed response headers and the bounded refusal record. Two
implementations reconstructed the candidate URL and tested the frozen URL
admission conditions without following the URL. The human view disclosed only
the permitted host/scheme/port, sizes/checksums and predicate/refusal labels.
Signed query values, path contents and all other header values remain human
UNREVIEWED. No new source request, model payload or package import occurred.

**Finding.** Prediction passed:True. Derived result:
```json
{
  "response_status": 302,
  "Location_count": 1,
  "raw_error_type": "ValueError",
  "retained_reason": "URL_COMPONENTS",
  "reconstructed_reason": "URL_COMPONENTS",
  "criteria": {
    "URL_scalar_bound": true,
    "URL_ASCII": true,
    "URL_no_controls_backslash": true,
    "scheme_https": true,
    "no_userinfo": true,
    "no_fragment": true,
    "host_allowed": false,
    "port_443": true,
    "exact_netloc": true,
    "absolute_path": true,
    "path_scalar_bound": true,
    "not_cycle": true,
    "redirect_budget": true
  },
  "at_least_one_failed_predicate": true,
  "candidate_metadata": {
    "scheme": "https",
    "hostname": "us.aws.cdn.hf.co",
    "port_status": "IMPLICIT_443",
    "URL_scalars": 1179,
    "URL_SHA256": "7e2a13a085f08791217f41df6e23e22b3c3d5940d3dc25b3c71deb7aaf3df918",
    "path_scalars": 104,
    "path_SHA256": "2bd841fe2a1e955e085e5983ee54256c968d57834d031400f430570d4a3be715",
    "query_scalars": 1050,
    "query_SHA256": "8254858c184cb5e1bd153c809e550c75beb83ac6ce3b69cb566e5ad29b236248",
    "query_present": true,
    "path_query_contents_and_other_headers_human_UNREVIEWED": true
  },
  "retained_JSON_not_wire_header_octets": true
}
```
Gates:{"both_ready": true, "diagnostics_absent": true, "explicit_named_failed_predicate": true, "independent_projection_agreement": true, "no_queries": true, "source_caches_empty": true, "source_identities_exact": true, "zero_denials": true}. This is a new
metadata diagnosis. E885's original oneGET/302/zeroentity/NOT_READY projection
and its omitted cause/target were not rewritten or backfilled.

**Limitations.** These retained files are UTF8JSON containing urllib-parsed
header entries. They are not original HTTP wire-header octets. E884/E885raw
header terminology must be read with this limitation; missing wire details and
strict wire framing remain UNKNOWN. Agreement shares stdlibURL parsing, OS,
JSON/hash primitives and the same retained server evidence. It is not an
independent external witness or proof of host legitimacy, safety, complete
terms, server availability, a successful future download or correct model use.
No new hostname is authorized by this result. E884prelaunchpartial/runEMPTY/
missingoriginals remain preserved. No manuscript language/key/plant identity/
sound/meaning/translation was tested.

**Next step.** Use this specific derived refusal as the evidence for a separately registered minimal transport change, retaining exact source revision/size/checksum and all other gates. No automatic request, broader host wildcard, retry of E885 or model loading.

## Correctness and preservation

39fresh sourcefreecases/5failure stages;0actual
metadata semantic reads or requests in qualification. Synthetic badhost/scheme/
port/userinfo/controls/duplicates/encoding/caps/refusal mismatch/unknownmessage/
independent gate mutations/summary omission and cap cases preserved. Unchanged
E865reader5/process3/gate10 reused, not fresh. BASEproducer/BUNDLEDreference
each used isolatedno-site-no-bytecode/freshsourceprefix/projectcache-TEMP and
unchanged audit blocks; zero denials required. Independent source identity/
JSON normalization/projection comparison, not external scientific replication.
Freeze395bindings/32selected runtime
fingerprints; final417bindings. Driver1.303831s/
guard3.067221s. One2456ASCIIprojection COMPLETE/exclusive
intent/strictpairedreturn/allchildrenended. Protocol
experiments/E886_RETAINED_REDIRECT_REFUSAL_METADATA_PROTOCOL.md; original final
results/E886/v1/independent_audit.json; exposuredata/metadata/E886_exposure_log.json.

186closed scopes/15originalP0partials. Raw/checksums/witnesses/uncertainty/
frozennegatives/missingoriginals/closedbudgets/splits-exposures/holdouts/E847flags/
LFS/Gitmap preserved. No new requests/host permission/weightbytes/deserialization/
model/controlimages/native protectedbody/features/statistics/training/holdouts/
push/publication/contact/cloud/reset. GoalACTIVEtargetaround1%remaining.
