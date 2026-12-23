_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E783 — One volume-8 scan lead with conflicting catalogue date

## Plain-language explanation

Searching explicitly for volume8 found a Hermes journal record that the earlier
year searches missed. Its catalogue date is1886, whereas the target Rose article
is catalogued in Hermes8(3),1874. The record supplies an actual PDF filename,
size and checksums. These are enough to register a scan-identity test, not enough
to call the source the right issue or claim that it contains the article.

The neighboring-year1873 search returned zero. We have not corrected either
year. The next step is one bounded PDF admission and fixed early-page reading
to check what the printed source actually says. No Voynich language or key is
implied by finding an older shorthand text.

## Fixed method and results

Registration `3606ccb6b`; qualified producer/separate checker freeze committed
before requests in `fb6ba8c1f`. Exactly two catalogue queries and one selected
metadata GET, no repeats, pagination or substitute candidates:

- `title:hermes AND volume:8 AND mediatype:texts`: numFound1/docs1, complete453bytes,
  SHA256 `ab277699366e9b858cedea9e6aa378d2918a2ad69078f10fd7205c823ec89afa`.
- `title:hermes AND date:1873 AND mediatype:texts`: numFound0/docs0, complete381bytes,
  SHA256 `29d87e8792f753dbb562586cf4ecd99159ec1a95ad3cbbfd701af415d8bf40ff`.
- Documented metadata URL `https://archive.org/metadata/hermeswies08wies`:
  complete96,808bytes, SHA256
  `71b669618c10424ef75f860f142f747ab75f437c1e793932b14c6f9fd6f69342`.

All exactURL200/identityJSON/retainedentity gates passed. Raw sources are
`data/raw/external_methods/E783/00_entity.bin` through `02_entity.bin`.
The sole catalogue record has literal identifier `hermeswies08wies`, title
`Hermes`, volume`8`, date`1886-01-01T00:00:00Z`; its explicit volume qualified the
pre-registered OR locator despite the date conflict. No date was inferred from ID.

The separate item metadata gives titleHermes, volume8, date1886, description
"Zeitschrift für klassische Philologie", UniversityofToronto/Robarts source,
German language metadata and claimed imagecount520. The frozen E781 container
checks pass title/journal-description/volume but fail year1874. **P1 metadata
admission PASS; P2 LEAD_OR_UNKNOWN, not CONTAINER_METADATA_ONLY.** Language here
describes the journal record and says nothing about the Voynich manuscript.

One PDF-like entry among22providedfiles: literal `hermeswies08wies.pdf`, source
derivative, formatTextPDF, size24,674,631bytes, md5
`905ceeb9093a0c2d397846c576e0dfcd`, sha1
`4288fe43f77e42e9ed5d4e425b5460ec7c03c15b`. Metadata explicitly warns
`pdf_degraded=invalid-jp2-headers`; this does not diagnose actual readability.
No file path or payload filename was guessed; no PDF was downloaded in E783.
No private flag occurs on this supplied entry; public accessibility still untested.

## Checks and limitations

Sixteen target-field/type/conflict, four cross-query selection, two exact URLs,
four invalid indices, three invalid slot counts and two exclusive-path controls
passed source-free, plus unchanged E781 gates. New locator deliberately permits
volume evidence despite another conflicting field; even punctuation after a
leading year qualifies under the literal boundary rule. These controls concern
leads only; they do not validate uncertain dates. Earlier E782 string-only
selection and E780 documentation failure remain frozen and closed.

Pre-data independent implementation audit passes19bindings, reconstructs all
implementation, shared standard-library assumptions, no external scholarly
review, no universalwire validation. All completed guards clean; owned stages ended.

Three metadata GETs total, zero PDF/image/fulltext/article/rule reads. Native and
protected bodies/globaldictionary remain closed; no new native image. Preserve
rawchecksums, separate witness/copy identity, failed predictions and exposure logs.
Actual source year, pagecount, Rose article presence and complete operational
encoder remain unknown. Structural fit is not translation; no sounds, intended
key, meaning, language identification or decipherment is established.
