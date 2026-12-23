# LR081: supervised Copiale image-reading lead; exact-source control still incomplete

## Plain-language explanation

**Question.** Does the newer Copiale project provide a reliable example of
learning to read a historical cipher, and can it improve our known-answer control?

**Approach.** Review the authors' paper, repository, one text-split listing and
their linked dataset card. Preserve access failures and distinguish what they
report from what we have acquired and verified ourselves.

**Findings.** The paper teaches a model with German answer lines. It reports
improved reading after handwriting pretraining. The repository provides text
splits and links to images. Its training-file representation still contains
editorial markers and unresolved logogram labels. No complete machine-readable
codebook was established in the reviewed material; the training script could
not be retrieved through this bounded web review.

**Significance.** This is a useful supervised control lead. It does not supply
the missing Voynich answers. We cannot apply its success rate to Voynich or
assume a larger model will solve unknown meanings without equivalent evidence.

**Limitations.** These are selected web representations, not source-file
bytes. The image viewer reports a missing path; that does not prove the dataset
itself is unavailable. We have not tested line alignment, split independence,
image provenance or exact source normalization. No training or images were run.

**Next step.** Acquire bounded, explicitly linked text metadata as raw bytes,
then test whether its page-line identifiers and answer text correspond to our
original Copiale source. Keep all of it development material. Image/model work
requires a separately registered readiness check and a concrete run estimate.

## Primary-source observations

The [paper, arxivv2](https://arxiv.org/html/2604.23683v2) describes TrOCR
handwriting pretraining followed by fine-tuning on cipher-image/German-answer
pairs. It reports1269training/175validation/370test lines and test11.03%CER,
33.03%WER, versus46.10%/98.48%for its baseline. These are author-reported
results, not our reproduction. The reviewed text does not establish page-group
independence of the Copiale splits or a complete literal-normalization ledger.

The [repository](https://github.com/leitro/Decipher-from-Pixels-Copiale)
lists train/valid/test `.gt` files and a separate image download. Its README
declares MIT and explains image-ID/plaintext rows. Actual pretraining and
Copiale images are not contained in that repository checkout. The script and
LICENSEfile review attempts failed(cache miss/timeout), so a repository claim
is not an independently read license file or executed implementation.

The [training-file representation](https://github.com/leitro/Decipher-from-Pixels-Copiale/blob/main/copiale_gt/train.gt)
exposes page-line identifiers alongside internal capitalN, asterisk logogram
labels, brace alternatives and catchword-like hash records. Those observations
show that “plaintext” must not automatically mean clean ordinary German.
No raw manifest has yet been acquired or parsed in this review.

The linked [dataset card](https://huggingface.co/datasets/leitro/Copiale_Lines)
declares1814rows/52.6MBand MITmetadata, with split images and metadata.csvfiles.
Its viewer reports StreamingRowsError/FileNotFoundError for a train/1-1.pngpath
at revision112c85e901e00fad434215664ab9aeb6a867a989. The card's example instead
uses train/images/1-2.png. Record this mismatch as a delivery/representation
question, not a finding that images do not exist. No request for either path
was made and no manuscript pixel image was displayed in this review.

## Inferences and readiness

The declared1814rows differ from our1819BODY-plus-CATCHWORDformat candidates.
This is a count comparison across publications, not an alignment result: the
sources may use different coverage or row definitions. We must acquire and
check exact identifiers before making source-equivalence claims. It is not
appropriate to tune away five rows or regard the newer file as corrected truth.

A supervised known-German result tests a different question from discovering
an unknown script/language without paired meanings. It can still test visual
reading, error propagation and holdout discipline. No algorithm replacement,
language hypothesis or native feature is adopted from this review.

All Copiale materials remain AUTHENTIC_CIPHER_CONTROL_DEVELOPMENT_ENTIRE_WORK.
The authors' split names are documentary source labels; they are not newly
blind project validation or final data. Exact reader/answer readiness remains
incomplete. The 2011supplied partial bridge and its uncertainty are unchanged.

## Preservation and bounds

Five saved web calls comprise8primary opens/clicks and4finds; both caps are
closed. Three repository small-file attempts, including failures, exhaust that
cap. The optional query was unused and is closed. Returned representations,
call arguments and hashes are retained; no claim of original HTTPfile bytes.
An independent receipt check verifies the budgets and documentary indicators.

No download of data/source files, trained model, code execution, image request,
new native/protected exposure, installation, GPU/Azure, contact/publication or
reset occurred. The short audit's physical storage guard was clean.

[Scope](../literature/notes/LR081_copiale_2026_repository_scope.md),
receipt audit.
