from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR052_preregistration.json');verify_bindings(p['bindings']);o=Path('results/LR052');o.mkdir(exist_ok=False);raw=sorted(q.as_posix() for q in Path('literature/raw').glob('LR052*json'));assert len(raw)==2;calls=[load(q) for q in raw];queries=sum(len(v['args'].get('search_query',[])) for v in calls);opens=sum(len(v['args'].get('open',[])) for v in calls);finds=sum(len(v['args'].get('find',[])) for v in calls);assert (queries,opens,finds)==(4,1,1);report='reports/LR052_TARGETED_CATALOG_ROUTE_REPORT.md';Path(report).write_text('''# LR052 — Targeted catalog route closed without an admitted comparison

Four frozen targeted queries, one catalogopen and onefind, zero manuscriptimages. Search/provider representations retained; the catalogwebopen timedout andfind returnedno usabletext. No search-ranked individualitem was admitted under explicit period/script/access criteria. Incidental late/unrelated metadata examples did not become features or anchors.

Separately registered E464/E465ordinaryHTTP index acquisitions later succeeded and preserve this failed webroute. E466complete source-order metadata extraction with narrow duplicate-label correction remainsNOT_READY under its strict date/place policy. E467then checks three fixed geographic XMLleads, none admitted; one source capped, two scripts/dates do not qualify. Those are separate completed protocols, not retroactive LR052websuccess or parameter rescue. All source versions/negative outcomes preserved.

H012Indianjoining hypothesis remains untested. No glyphsimilarity, origin/language/key identification or historic handwriting comparison performed. Source-availability limitations do not refute the clue. Keep specificitemmetadata requirements and both script/date uncertainties rather than substituting geography, language or modernfonts.

## Plain-language explanation

**Question.** Can targeted catalog searches locate a suitable dated Indian-script sample?

**Approach.** We used fixed institutional queries and kept the source limits, then checked later retrieval stages separately.

**Findings.** This route has not produced an admitted comparison sample. The later catalog work improves reproducible source access, but individual script/date readiness still fails.

**Limitations.** Search indexing and small metadata budgets restrict the result. It does not show suitable manuscripts are absent.

**Next step.** Retain the clue for better source material and continue controlled writing-unit/decoder experiments without calling them a historical script comparison.

[Scope](../experiments/LR052_TARGETED_PERIOD_CATALOG_RECORD_SCOPE.md), [E467](E467_STRUCTURED_SOURCE_SCRIPT_READINESS_REPORT.md). No native/protected values, GPU/Azure/contact/publication/reset.
''',encoding='utf8');dump(o/'retention_validation.json',dict(status='pass_retained_closed_source_route',queries=queries,opens=opens,finds=finds,comparator_ready=False,manual_views=0));bindings={**p['bindings'],**{q:sha(q) for q in raw},'results/E467/retention_validation.json':sha('results/E467/retention_validation.json')};print(dict(sealed=seal('LR052',report,'LR052targeted4query/1open/1find metadata route closed withoutadmittedperiodscript source; laterE464–467separate results preserved,H012untested. No pixels/language assignment.',raw,'Bounded catalog documentary route, no admitted source comparison',bindings)))
