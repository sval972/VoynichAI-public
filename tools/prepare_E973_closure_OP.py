from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E973_io as io
a=io.read(io.BASE+'/independent_audit.json');p=a['projection'];c=p['catalogue'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and c['selected_record_index']==0 and c['selected_DOI']=='10.1080/01611194.2024.2396800'and c['derived_resolver_URL']==c['records'][0]['reported_URL'];q=io.read(io.BASE+'/qualification.json');i=io.read(io.BASE+'/reading/intent.json')
io.write('data/metadata/E973_resolver_URL_field_interpretation.json',dict(utc=io.now(),derived_resolver_URL_equals_reported_catalogue_URL=True,derived_resolver_URL=c['derived_resolver_URL'],original_projection_fields_unchanged=True,clarification='Constructed resolver happens to equal reported catalogue URL. It IS present in catalogue metadata; neither is an observed publisher page or work authentication. Original field names containing not_observed denote lack of primary-publisher/source admission, not literal absence from metadata.',reported_total_results_is_broad_query_count_not_exact_title_matches=True))
text=f'''# E973 — Exact title and DOI found in one catalogue response

21October2026. P0PASS_SCOPED_PROVENANCE;
P1EXACT_TITLE_DOI_CATALOGUE_LEAD_ONLY/predictionTrue.273closed/21originalpartials.

## Plain-language explanation

**Question.** Does one fixed three-record catalogue query identify the distinct
historical key-instructions study named in E972's already read search window?

**Approach.** Make one registered bounded JSONGET. Two independent strictJSON/
header/title/DOI interpreters inspect the same unchanged response. Preserve raw
title spelling; use only the declared ASCIIcase-and-space view for matching.

**Findings.** Record0matches the full title and supplies DOI
10.1080/01611194.2024.2396800 . The catalogue labels it a journal article and
reports an issued date29September2024. Two other returned records do not match.
No author field, abstract, article, cipher/key/answer or native text was requested.
The constructed resolver URL equals the reported catalogue URL; it is not an
observed publisher page or independently authenticated work identity.

**Limitations.** This is provider metadata, not a verified date/authorship,
complete historical algorithm or decipherment. Reported total7886438is the
provider's broad ranked-query count, NOT that many exact-title matches. The PDF
link's MIMEis unspecified and its intended role similarity-checking; no access,
format, licence or reusable-content guarantee follows. No linked request ran.

**Next step.** After literal DOIhistory/manual review and a new registration,
consider one bounded primary-source identity/method window. Require a complete
operational rule/input contract and independent known-answer examples before
implementation. No automatic article retrieval or native/holdout admission.

## Exact acquisition, representation and human exposure

ONE ordinary verified-TLS no-follow GET at the literal frozen APIURL. One logical
opener call, client-reported200/applicationJSON, complete1495byte entity SHA256
c11800642dff123885df2d671fb2d5a6ecda5f81644a96f4f344ca548d1e785f . No declared
Content-Length or charset; UTF8was explicitly assumed and strict decode passed.
Raw clientheaders are representations, not original wire octets. No physical
network/proxy/DNS/cache/request-count trace; no retry/redirect/TLS workaround.
partial_entity.bin is ABSENT; count/hashNone, not an empty fetched partial.
Request/source worker and metadata actors/controller/outers all0-ended.

Complete rawJSON retained. Both fresh interpreters and integrity/closure steps
machine-read it; not zero-file-I/O or independent documentary witnesses. Only
the declared safe common metadata projection was humanread once in full:
{i['projection_scalars']}ASCIIscalars, COMPLETE_WINDOW. Rawheaders/privateerrors/
unrequested fields were not manually displayed. All3records, order, duplicate
links, missingfieldpresence/None, title punctuation/case and source assertions
remain. Derived matching never rewrites source. Nonselected identities are not
independent witnesses or alternative method leads admitted by this result.

Field interpretation notice data/metadata/E973_resolver_URL_field_interpretation.json
clarifies that constructed resolver URL IS also literally reported in this
catalogue. Frozen names containing not_observed describe no primary publisher/
work authentication; they cannot be used to claim literal absence from metadata.
Original projection/final/fields remain unchanged. No publisher content read.

## Correctness and frozen process

{len(q['cases'])}owned header/JSON/title/DOI/schema/GET/source cases passed before
request, plus9malformedpacket refusals. Controls distinguish complete/incomplete/
overcap/lengthmismatch/readerror/transport/HTTPerror/reportedURLmismatch/closeerror;
exactGET/URL/headers/onecall/readcap. Header rules JSON/UTF8only, duplicates,
length/framing/encoding; strictJSON duplicates/nonfinite/invalidUTF8/BOM/surrogates/
deepinvalid/caps; ASCIIvsUnicode whitespace/title punctuation/prefix/DOIgrammar,
missing metadata/recordorder/3vs4records/linkcaps/extraabstract refusal.
Four fresh fullflows positive/negative/None/refusal, six both-position real
failed/missing/deadline controls, standaloneactualworker/duplicatefinal/four
strictJSONcases and17exact acquisition/analysisouter cases pass. This does not
qualify a real backend or historical semantics through owned stubs.

Code/protocol/query/config/manifest/fixtures/runtime frozen and ordinary release
committed before source. Exact launch terminal awaited; OP007phases used with
immutable configs/PIDparents/rawstdio/input-before-after/hash/terminal/final
strict-reread checks. Shared packet/JSONlibrary/hash/OS/client assumptions remain
explicit; independent algorithms are not outside scholarly review.

This is a distinct newly observed key-instructions title, not excludedMaximilian
DOI/grammar repair, Borg/Copiale retry, E970companion rescue or E972tail reading.
E972tail5712/E970tail9736stayCLOSED, no largerE971toy/nativecontext assumption.
E967/E968originalpartials/absences and all priorfrozennegatives/closedbudgets
preserved. E896ignored local catalogue parent not reopened/promoted. No local
native body/image/features/statistics/calibration or split-role change; all
native47TRAIN28VAL26FINAL/publicexclusions/uncertainty/holdouts/separatewitnesses/
raw/checksums/21originalpartials/LFS/map intact. All artifacts local/localCPU,
no push/publish/contact/cloud/provision/reset. GoalACTIVEtoabout1%remaining with
finish/checkpoint reserve. No language/key/sound/meaning/decipherment established.
''';io.local('data/metadata/E973_report_draft.md').open('xb').write(text.encode())
io.write('data/metadata/E973_closure_plan.json',dict(**{k:a[k]for k in ['P0','P1','prediction_pass']},latest_state_text='''## Latest E973 — exact-title catalogue DOI lead only

P0PASS/EXACT_TITLE_DOI_CATALOGUE_LEAD_ONLY/True. One catalogueGET200/JSON1495B/
3records; record0matches title and DOI10.1080/01611194.2024.2396800. Reported
issued2024-09-29, not authenticated. ConstructedresolverURL equals reportedURL,
neither publisher/content/rights/method proof; no links followed. One projection
COMPLETE, independentJSON/header/title interpreters and all actors0-ended.
reports/E973_KEY_INSTRUCTIONS_CATALOGUE_REPORT.md. No native/article admission.
''',next_state_text='''## Immediate next

After exactDOIhistory/manual review and a NEW frozen registration, consider one
primary identity/method window for E973selected key-instructions study. Require
complete rule/input and independent worked controls before any implementation.
CatalogueURI/date/type are assertions only; no PDF/rights/access guarantee.
No excludedMaximilian/Borg/Copiale/E970retry or oldtail/feature/holdout rescue.
Continue about1%target with finish/checkpoint/localcommit reserve.
'''))
print('E973 positive catalogue-only closure prepared; URL field interpretation and broad query count explicit.')
