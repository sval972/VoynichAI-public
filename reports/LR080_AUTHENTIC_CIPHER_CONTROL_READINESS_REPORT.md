# LR080: authentic cipher material acquired; exact decoder benchmark not yet ready

## Plain-language explanation

**Question.** Can we test broader decoding ideas against a real historical
manuscript whose published decipherment is available?

**Approach.** Consult original researchers' sources, acquire the transcription,
German answer file and original paper, and preserve their exact bytes and
separate roles. Check source framing before building any reader.

**Findings.** All three files are acquired and audited. The paper describes
shared sound values, encoded spaces, multi-letter outputs and a sign that
repeats the preceding consonant. This motivates broader reader controls.
The German file retains special notation, including unresolved logograms and
internal capital letters. It cannot automatically serve as clean answer text.

**Significance.** An authentic control can expose assumptions our artificial
systems omit. Success on it would improve confidence in a method's capability;
it would still not establish that Voynich uses the same mechanism.

**Limitations.** No new key, automatic decipherment, line alignment or exact
reconstruction has been produced. Published answers and source examples are
development material, with possible model-pretraining exposure. There is no
blind-discovery or untouched-source evaluation claim.

**Next step.** Register a lossless page/line/unit-format index for both files,
retaining comments, catchwords, uncertainties and answer notation. Qualify
correspondence before fitting a broader decoder. Separately inspect the new
2026 paired-data research if useful; do not assume it solves an unknown script.

## Sources and mechanism, with distinct evidential roles

The original project page identifies a105-page German society manuscript,
attributes decipherment to Knight, Megyesi and Schaefer, and supplies the exact
transcription and deciphered-text links used here. Its current dating is around
1730; the2011paper's1866dating is retained as an earlier statement, not merged
with the current account. Web-page update dates do not prove changes to file
contents. [Original researchers' institutional page](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher).

The2011paper documents unsuccessful initial attacks and a revised mechanism
including contextual doubling, several output lengths and ambiguous historical
spellings. Its originally partial transcription and unresolved large signs
must be distinguished from the later downloadable full-text files. No machine
key is inferred by copying PDF character extraction: its embedded glyph font
can make extracted keyboard characters differ from the visible signs.
[Primary paper](https://aclanthology.org/W11-1202.pdf).

PDF pages2and7were visually consulted, source-guided. Page2contains Figure1's
reproduced manuscript example; page7contains Figure6's key and caveats. Record
this documentary image exposure explicitly. The original scope allowed paper
review but said no manuscript-image views; its wording is too broad to claim
zero manuscript pixels were seen. There were zero standalone manuscript image
requests, and no new image benchmark or blind physical reading is claimed.

A2026abstract advertises a line-level image/German-plaintext dataset with
pretraining followed by cipher-specific fine-tuning. Only its abstract/version
metadata were read; the paper, repository and results remain unaudited. Paired
training material for a known decipherment is not evidence of deciphering
Voynich without target readings. [Authors' v2abstract](https://arxiv.org/abs/2604.23683v2).

The DECRYPT project advertises public resources; its database has separate
terms, and some content can be restricted without an account. This is not a
blanket license for every historical image or file. No account/contact or
DECODE item acquisition occurs. [Project](https://de-crypt.org/),
[database terms](https://de-crypt.org/termsofuse.php).

## Exact retained artifacts

|Role|Bytes|SHA256|
|---|---:|---|
|Cipher transcription development|242736|10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537|
|German answer development|89504|7ed027ae9af45893e68ed3054528e77f92ff97fd4b039930d34b8bc42cb6c4c2|
|2011documentary paper|678925|5ec2ac44f61841278fcf2ec05a04c089e4716425846fa5c0aeb71180651eea7a|

Both text files decode as UTF8, have no BOM/NUL/CR, and retain finalLF. They
have3858and1934LFbytes respectively; unequal file lines are not an alignment.
The German file's indented header repeats transcription notes; the framing
selector lists only exact prefix##comments, so its empty German prefix list
does NOTmean the file has no comments. Later parsing must preserve indentation.
The paper is an8-page unencryptedPDF. All raw bytes/response headers/hashes,
source roles, PDFinfo, extracted text and paper renders remain separate.
Whole work role AUTHENTIC_CIPHER_CONTROL_DEVELOPMENT_ENTIRE_WORK. Source
accuracy and item-level reuse rights remain unqualified; no redistribution.

## Failures, amendments and verification

The first three requests were blocked by local socket permissions before any
HTTP response. They are preserved, not labeled missing online sources. A
registered amendment allowed one permission-reviewed delivery of the exact
same URLs with separate outputs. Three200responses total1011165bytes; no
redirect, changed source, mirror or further retry. Six logical attempts total.

The original framing script found pdfinfo but failed because pdftotext is absent.
Its partial output/code/log remain unchanged. An additive frozen version uses
the already-local, hash-verified pypdf6.10.0, with no installation or new download.
Source bytes and selected paper pages remain identical. Completed stages are
physically clean; logical/environment failures are separately recorded.

Independent artifact audit checks every response status/length/hash, UTF8
framing, PDF/PNG signatures and sizes, source-role identities and all retained
web-operation bounds. It is not independent historical or decipherment review.
Twoqueries/eightopens/twofinds in four complete returned web representations;
two remaining find slots closed. Zero native/protected-source exposure, new
native images, external manuscript-image requests, model runs, GPU/Azure,
publication/contact or reset. No readiness for exact decoder scoring yet.

[Scope](../literature/notes/LR080_authentic_cipher_control_scope.md),
source audit,
visual consultation.
