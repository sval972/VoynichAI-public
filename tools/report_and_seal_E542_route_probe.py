from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E542_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E542_output_binding_v1.json')['bindings']};verify_bindings(bindings);a=load('results/E542/v1/independent_route_byte_audit.json');s=load('results/E542/v1/summary.json');assert a['status']=='pass' and s['P1_direct_bytes_exact'] and s['P2']=='FAIL'
for tag in ['E542_PUBLISHED_ROUTE_PAIRED_BYTE_PROBES','E542_INDEPENDENT_ROUTE_BYTE_AUDIT']:check_guard(tag)
report='reports/E542_PUBLISHED_ROUTE_BYTE_EQUIVALENCE_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E542 — Published download route matches probed bytes but offers no clear speed advantage

The sole accepted filedownloadanchor discovered in the preserved [Zenodo record](https://zenodo.org/records/18827108) is the direct recordfileURL with download=1. Its two fixed1MiBranges exactlymatch the previously preserved sourcebytes and expectedSHA256. Paired APIrequests match too. FiveGETs total include the82633byteHTMLrecord; all rawresponses/headers/hashes remain inside the project, with no archive or nativeimage decoding.

Range0direct/APItimes are30.826/22.275seconds; range284164096direct/API are17.084/24.814seconds. P1byteequivalence is supported for those two ranges. P2requires direct under half of paired APItime in both comparisons and fails. These short concurrent-background samples do not establish sustainedthroughput or a general routing advantage. No transferroute is switched. The full published MD5and locally computedSHA256are still mandatory before any actualarchive work; matching two ranges does not verify an entire1.9GBsource or authorize imageaccess.

Independent audit replays exactHTTP206ContentRange/length/identityencoding/bodyhashes, discovers anchors with a separateparsing approach, checks originalrecordchecksum and paired calculations. Allfour1MiBpayloads and theHTMLresponseare retained; inherited4MiBchunk67is hash-bound locally but not newly staged inGit. All physicalguards clean. This is operational source readiness, not language/glyph/decipherment evidence, model fitting or newprotectedcontent.

## Plain-language explanation

**Question.** Could the source's other published download link make the slow transfer faster?

**Approach.** We downloaded the same small fixed pieces through both links and compared their bytes and timings.

**Findings.** Both links delivered matching pieces. The alternate link was not consistently faster.

**Limitations.** Two pieces cannot prove the entire file or long-term speed. The full download still needs its final checksum.

**Next step.** Keep the existing source route and improve bounded request scheduling while preserving all saved chunks and integrity checks.
''',encoding='utf8')
dump(Path('results/E542/retention_validation.json'),dict(status='pass_probe_bytes_speed_prediction_failed',requests=5,complete_exact_range_bodies=4,direct_ranges_exact=True,speed_advantage_established=False,source_route_switched=False,native_pixels_or_archive_decode=False))
extra=[q.as_posix() for q in Path('data/raw/E542_route_probes').rglob('*') if q.is_file()]
print(dict(sealed=seal('E542',report,'E542 publisheddirectfile/API4fixed1MiBbodiesmatchpreservedbytes;5GETsaudited, speedpredictionfails30.83/22.27and17.08/24.81s. Existingroutekept, fullchecksumstillneeded; noarchive/pixels.',extra,'Bounded transport-route byte equivalence and descriptive paired timing, not source-complete verification',bindings)))
