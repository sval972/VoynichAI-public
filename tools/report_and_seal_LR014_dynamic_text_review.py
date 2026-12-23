from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/LR014/v1');v=load(O/'validation.json');identity=load(O/'identity_scope.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_LR014_dynamic_text_review.py')
check_guard('LR014_independent_dynamic_text_review_v1');assert (v['complete_response_strings'],v['complete_chunks'],v['retained_characters'],v['anchors_exact'])==(2,20,66926,11)
summary='''Torsten Timm's article appeared online on 7 September2026 in Cryptologia. Its accessible publisher abstract argues that vocabulary, character use and word frequencies develop across the manuscript, citing connected similar-word networks, frequency-neighbor association and directional vocabulary asymmetry. It proposes iterative copying and modification as an explanation and challenges static-system assumptions. The publisher acknowledgment says an LLM assisted English drafting, not analysis, ideas or figures. Only indexed abstract, metadata and acknowledgments were consulted; full methods, formulas, comparison controls, corpus preprocessing, chronology assumptions, numeric results and code remain unexamined. The cited2022 human-gibberish study was not reexamined. These are author statements, not this project's replication.'''
assert len(summary.split())<=180
p=Path('reports/LR014_DYNAMIC_TEXT_SOURCE_LIMITS_REPORT.md');assert not p.exists()
p.write_text(f'''# LR014 — Dynamic-text claims and source limits

2026-10-04. Primary source identity and accessible scope verified; no native experiment or paper replication.

## Accessible primary source

{summary}

[Publisher article](https://www.tandfonline.com/doi/full/10.1080/01611194.2026.2693462), DOI10.1080/01611194.2026.2693462. Source-derived summary: {len(summary.split())} words. No verbatim prose quotation is used in this report.

## Our inference and research implications

Changing observed word frequencies does not by itself identify which part of a system changes. A fixed, invertible encoding can carry a sequence whose topic distribution varies. A time-homogeneous generative rule can have changing marginal distributions because of its initial state or changing latent topic. Connected edit-neighbor graphs and frequency-degree association also require controls for vocabulary geometry, sampling, representation and how frequencies are assigned. These are logical distinctions, not a finding that the paper omitted such controls: its full methods are unavailable here.

Manuscript order must also be distinguished from composition chronology before interpreting a directional pattern historically. No chronology has been inferred locally. A dynamic copying mechanism is a candidate; the abstract does not supply an independently verified translation, recovery method or universal rejection of fixed ciphers/natural languages. Existing E004–E006 copying/generator failures and E188 adaptive TRAIN repetition limits remain intact. They do not reject every nonsemantic model.

The next useful control is a separately registered, generated example with a fixed reversible code and fixed latent-state transition rule, checking whether vocabulary-frequency drift and a connected edit graph can coexist without changing its encoding rules. This would test the specificity of an inference, not replicate unseen paper estimators or certify a Voynich mechanism. Any manuscript comparison needs its own frozen controls and exposure contract.

## Access, retention and verification

Four primary-filtered queries and four ordinary openings exhaust the registered scope; no cached finds were needed. Full publisherHTML, abstract opening, PDF and CrossrefAPI return tool errors. No HTTP status, paywall reason or successful PDF acquisition is inferred from those errors. Search returned indexed publisher material; unrelated journal listings, GitHub gists and other papers remain raw-retained but are not supporting evidence or adopted sources. No installation, shell download, dataset/code import, GPU, Azure, reset, publication or researcher contact occurred.

Two complete tool strings contain **66,926 characters** in **20 ordered chunks**. Eleven literal identity/support/error anchors, exact reassembly, UTF-8 bytes, hashes, budget and discovery-exposure records pass independent verification. The storage guard reports no events. Raw excerpts may incidentally mention public examples; all are documentary public discovery and excluded from new native features, key selection, aggregates and fresh confirmation. No native/CAL/FINAL text was processed.

## Plain-language explanation

**Question.** Does changing vocabulary show that the manuscript's writing rules themselves changed?

**Approach.** We reviewed the accessible primary abstract and separated the author's claims from what we can verify. We also distinguished changing content from changing rules.

**Findings.** The proposed copying explanation deserves a competing test. We could not read the detailed methods, and changing content alone cannot identify a writing process.

**Limitations.** This is a limited source review, not a reproduction of the article's measurements or a rejection of its full argument.

**Next step.** Register a known-answer control showing what fixed rules can produce, while continuing the independent unknown-key decoder tests.

[Scope](../literature/notes/LR014_dynamic_text_scope.md), [identity/limits](../results/LR014/v1/identity_scope.json), [independent audit](../results/LR014/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),source_derived_words=len(summary.split()),no_full_method_or_replication_claim=True,plain_language=True))
# Generic helper does not glob literature/raw folders; include every retained local source explicitly.
paths=['literature/notes/LR014_dynamic_text_scope.md']+[p.as_posix() for p in Path('data/raw/LR014_dynamic_text').rglob('*') if p.is_file()]
n=seal('LR014',p.as_posix(),'LR014 primary dynamic-text abstract/metadata verified: 66,926 tool characters/20chunks/11anchors. Full methods/data/code unavailable and unexamined; vocabulary drift is not alone a changing-rule or meaning certificate. New fixed-rule generated control needs separate registration.',paths,'bounded primary abstract/metadata review; documentary discovery, no native replication or family rejection')
print(dict(status='sealed',paths=n))
