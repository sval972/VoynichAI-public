from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import seal
sources=['data/raw/E433_annotation_docs/README.md','data/raw/E433_annotation_docs/VERSION.json',
 'results/E433/retention_validation.json','results/E473/v1/summary.json',
 'results/E471/retention_validation.json']
assert load('results/E433/retention_validation.json')['selected_commit']=='7580dafa624cf23a63665f4819022003f8d128ef'
report='reports/LR053_WEAK_ANNOTATION_PROVENANCE_NOTE.md'
assert not Path(report).exists()
Path(report).write_text('''# LR053 — The proposed word labels are edited EVA transliterations, not meanings

This is a documentary clarification from the previously acquired immutable E433 source files, recorded after E473 label availability. It is not a new experiment, source download or preregistered independent provenance audit.

The pinned README attributes its transliteration layer to community EVA witnesses, including Takahashi and Zandbergen–Landini, with editorial corrections and reading order by Alessandro Placa. It describes hand-traced baseline vectors and author-adjusted placements. Its Latin gloss layer is expressly interpretive. These are source claims, not our independent reconstruction of the edit history or physical accuracy.

The inspected repository commit is7580dafa624cf23a63665f4819022003f8d128ef. The source VERSION file separately advertises dataset version2026-07-18b and an underlying source-branch identifier334b73340. These are different provenance identifiers and must not be silently equated. The current note does not verify each label's witness/version/edit path.

E473 establishes that all47vectors in the fixed TRAIN region have proposed literal labels and that nineteen duplicated records agree within the same source. LR053 clarifies the documented convention, but it does not turn those duplicates into independent witnesses. A later comparison to ZL must account for the source's documented ZL ancestry; agreement could reflect copying, while disagreement could reflect an editorial choice rather than an independently confirmed correction.

E471 provides only one coarse original-image baseline association, not complete word-boundary validation. Therefore the labels can be retained as explicitly weak image/text proposals. Supervised ground-truth status, independent reading direction and exact physical glyph division remain unready. Latin-font shapes and EVA codepoint lengths cannot establish sounds or historical units.

Next prepare a bounded whole-set geometric image-pairing check under a separate protocol, retaining all47records and refusing out-of-support crops. Do not import Latin glosses, full-manuscript sidecars or protected text. Any future reader experiment must distinguish copying a proposed transliteration from deciphering the manuscript.

## Plain-language explanation

**Question.** What do the proposed word labels mean, and where did they come from?

**Approach.** We checked the exact documentation snapshot already saved in the project.

**Findings.** They are edited ways of typing the unknown marks using familiar characters. The source's proposed Latin meanings are a separate interpretation.

**Limitations.** Repeating a typed reading in two parts of one source does not confirm it independently. We have not reconstructed every edit or verified every word boundary.

**Next step.** Check image pairing while keeping the labels provisional and separate from meaning.

[Pinned source documentation](../data/raw/E433_annotation_docs/README.md), [source version](../data/raw/E433_annotation_docs/VERSION.json), [E433 acquisition](../results/E433/retention_validation.json), [complete weak labels](E473_WEAK_ANNOTATION_LABEL_READINESS_REPORT.md).
''',encoding='utf8')
o=Path('results/LR053');o.mkdir(parents=True,exist_ok=False)
dump(o/'retention_validation.json',dict(status='pass_documentary_note',
 convention_source_claim='edited EVA transliteration',physical_words_or_meanings=False,
 complete_edit_provenance_verified=False,new_downloads=0,manual_views=0,
 after_source_documentation_read_not_preregistered_experiment=True))
print(dict(sealed=seal('LR053',report,
 'LR053 pinned documentation identifies edited EVA ancestry and separate interpretive glosses. Source-internal agreements are not independent witnesses; full edit provenance and physical word bounds remain unverified.',
 ['tools/record_LR053_annotation_provenance.py'],
 'Existing-snapshot documentary attribution note, no external gloss or corpus access',
 {v:sha(v) for v in sources})))
