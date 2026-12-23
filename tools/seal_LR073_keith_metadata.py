from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','source_freeze']:b.update(load('data/metadata/LR073_'+n+'.json')['bindings'])
verify_bindings(b);check_guard('LR073_METADATA_RECEIPT_AUDIT')
a=load('results/LR073/independent_source_receipt_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5'])
p=Path('reports/LR073_KEITH_CATALOGUE_METADATA_REPORT.md');assert not p.exists()
p.write_text('''# LR073: printed-catalogue lookup and remaining uncertainty

## Plain-language explanation

**Question.** Can an old printed catalogue identify an actual text leaf of the
Indian comparison manuscript, following an earlier ornamental-page failure?

**Approach.** Four fixed searches target primary book and library repositories.
We screen returned title, author, institution and year metadata before opening
books or considering manuscript images.

**Finding.** The exact cited volume was not retrieved. Two related results
describe different books. Neither establishes the required body folio.

**Limits.** A failed search does not show that the book or page is unavailable.
No manuscript image was requested, and Indian-script similarity to Voynich
remains untested. Bibliographic similarity is not handwriting evidence.

**Next.** Preserve the exact citation as an unresolved lead. Stop this lookup
route until new documentary information appears; do not guess another leaf.
Continue the separately registered known-control search work.

## Receipt and identity screen

The four-query budget is exhausted, with zero primary opens, within-source
finds, image requests, or manuscript leaf requests. The parsed search response
is retained with a checksum; it is not a downloaded book or raw HTTP response.

The returned [India Office catalogue](https://books.google.com/books/about/Catalogue_of_Two_Collections_of_Sanskrit.html?id=sIMoAAAAYAAJ)
has the matching year1903 but a different institution, authors and publisher.
The [Bodleian catalogue, Volume2](https://books.google.com/books/about/Catalogue_of_Sanskrit_Manuscripts_in_the.html?id=RrHejWftO6IC)
has year1905 and a different title. These are metadata observations only;
contents were not opened and possible cross-references remain unknown.

Keith1903, Indian Institute catalogue, item44, printedp22 remains an unverified
documentary lead. No1v/2r/middle-leaf inference is admitted. H012 remains
untested. All five receipt gates pass and the terminal storage guard is clean.
No corpus, model, vocabulary, protected-text exposure, Azure resource,
publication, or contact changes follow from this documentary result.
''',encoding='utf8')
dump(Path('results/LR073/retention_validation.json'),dict(status='pass_bounded_metadata_lookup',all_complete=True,queries=4,opens=0,images=0,exact_target_retrieved=False))
print(seal('LR073',p.as_posix(),'LR073four fixed primary metadata searches do not retrieve exact Keith1903volume; two mismatched books retained,0opens/images, no leaf admission. H012untested.',['literature/raw/LR073_keith_metadata_search.json'],'Bounded documentary lookup with explicit identity mismatch and unresolved availability',b))
