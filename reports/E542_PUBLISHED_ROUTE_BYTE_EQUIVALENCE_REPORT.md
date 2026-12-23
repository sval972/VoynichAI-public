# E542 — Published download route matches probed bytes but offers no clear speed advantage

The sole accepted filedownloadanchor discovered in the preserved [Zenodo record](https://zenodo.org/records/18827108) is the direct recordfileURL with download=1. Its two fixed1MiBranges exactlymatch the previously preserved sourcebytes and expectedSHA256. Paired APIrequests match too. FiveGETs total include the82633byteHTMLrecord; all rawresponses/headers/hashes remain inside the project, with no archive or nativeimage decoding.

Range0direct/APItimes are30.826/22.275seconds; range284164096direct/API are17.084/24.814seconds. P1byteequivalence is supported for those two ranges. P2requires direct under half of paired APItime in both comparisons and fails. These short concurrent-background samples do not establish sustainedthroughput or a general routing advantage. No transferroute is switched. The full published MD5and locally computedSHA256are still mandatory before any actualarchive work; matching two ranges does not verify an entire1.9GBsource or authorize imageaccess.

Independent audit replays exactHTTP206ContentRange/length/identityencoding/bodyhashes, discovers anchors with a separateparsing approach, checks originalrecordchecksum and paired calculations. Allfour1MiBpayloads and theHTMLresponseare retained; inherited4MiBchunk67is hash-bound locally but not newly staged inGit. All physicalguards clean. This is operational source readiness, not language/glyph/decipherment evidence, model fitting or newprotectedcontent.

## Plain-language explanation

**Question.** Could the source's other published download link make the slow transfer faster?

**Approach.** We downloaded the same small fixed pieces through both links and compared their bytes and timings.

**Findings.** Both links delivered matching pieces. The alternate link was not consistently faster.

**Limitations.** Two pieces cannot prove the entire file or long-term speed. The full download still needs its final checksum.

**Next step.** Keep the existing source route and improve bounded request scheduling while preserving all saved chunks and integrity checks.
