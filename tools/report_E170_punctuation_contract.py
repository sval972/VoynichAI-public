from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E170/v1');v=load(O/'validation.json');s=load(O/'summary.json');assert v['status']=='pass'
p=Path('reports/E170_PUNCTUATION_CONTRACT_REPORT.md');assert not p.exists();rows=load(O/'source_summaries.json');fields=['lines','original_ready','new_contract_eligible','new_contract_ready','added_ready','new_contract_target_codepoints'];table_rows=[[z['source']]+[str(z[k]) for k in fields] for z in rows];header='| Source | Lines | Original ready | New eligible | New ready | Added ready | Reference characters |';table=header+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(z)+' |' for z in table_rows);status='PASS' if s['primary_pass'] else 'FAIL'
text=f"""# E170: Literal punctuation contract for known-script training

## Question and source evidence

Does an explicit documentary alphabet retaining colon and apostrophe provide at least ten usable practice lines in each of the four existing FIT groups? This is a data-contract qualification, with no images loaded, features computed, model scores or training. The [protocol](../experiments/E170_punctuation_contract_protocol_v1.md), [registration](../data/metadata/E170_preregistration.json) and [exposure record](../data/metadata/E170_exposure.json) precede qualification.

The already-read dataset paper describes colon as an export for Sof Pasuk and apostrophe for abbreviation dots or line fillers. It separately describes parentheses for additions or overwriting, square brackets for deletions/fillers, and slash for fantasy characters. Its description of a high point does not establish a universal exported Unicode codepoint. Five exact documentary spans are pinned by source hash, character offsets and span hash in the [anchor ledger](../results/E170/v1/documentary_anchors.json). That ledger locates documentary statements; it does not certify a physical glyph or the authors' export fidelity.

The new literal export32 alphabet preserves the original 30-class order (including blank), then appends U+0027 apostrophe and U+003A colon. No mark is stripped, normalized, expanded or merged. The entire line is excluded if it contains any <>[]()/ marker, another outside character, multiple Strings or no declared letter. Original geometry and fixed aspect-resized CTC time feasibility must also pass. The original view, labels and failed E160 volume prediction remain unchanged.

## Qualification result

{table}

All 194 already-exposed FIT rows were checked. The new contract retains all 92 original ready rows with exactly the same targets, adds {s['added_ready_rows']} ready rows, and contains {s['new_contract_ready_rows']} ready rows in total. The registered requirement of at least ten ready rows in every group is **{status}**. No source was substituted or omitted.

Eligible and ready differ because a literal target also needs valid geometry, the width cap and enough CTC time steps for repeated labels. Counts are documentary groups rather than independent scribal samples. This is an adaptive training view, not a held-out evaluation. Colon or apostrophe may represent a documentary transcription convention rather than a one-to-one physical glyph.

## Verification and limits

{v['fixture_tests']} source-free fixtures pass. Independent DOM parsing and raw XML attribute spans verify all 194 rows and {v['original_raw_spans_verified']} original spans. A separately written alphabet/whole-line exclusion/closed-form feasibility calculation reproduces every qualification, all 92 retained targets and {v['added_rows_verified']} added rows. All five documentary anchor spans and {v['prior_unique_hash_checks']} prior sealed paths are checked. [Validation](../results/E170/v1/validation.json), [summary](../results/E170/v1/summary.json) and [added rows](../results/E170/v1/added_ready_rows.json) preserve the result.

The atypical-final/allograph policy, physical glyph ownership and mixed image-rights gates remain unresolved. E166's failed CAL qualification remains failed; those exposed CAL sources cannot become FIT or pristine confirmation. No CAL, external FINAL, 59 unselected groups, author-test or native final content is inspected. No GPU, Azure or publication is used. This result neither names a Voynich language nor supplies a translation.

## Next step

[E171](../experiments/E171_design_brief.md) independently audits the distinct 32-class CTC and decoder contracts with source-free probability/gradient controls before any larger-alphabet reader is fitted. Existing 30-class weights must never be reinterpreted as 32-class weights. A later reader needs a new frozen training protocol and a separate genuinely unseen source contract.

## Plain-language explanation

Many of our practice lines were rejected because their transcriptions included punctuation our reader did not recognize. We checked what the dataset's authors say those marks mean, then allowed only two specifically documented marks: colon and apostrophe. We kept every character exactly as written and continued to reject editorial symbols.

This gives us {s['new_contract_ready_rows']} usable practice lines instead of 92. The minimum-per-manuscript check {('passed' if s['primary_pass'] else 'failed')}. We have not trained or improved a reader in this experiment; we have checked which unchanged transcriptions can enter a separate training view. We also have not shown that each exported mark corresponds to one visible manuscript character.

Next we will verify that the reading mathematics handles the larger alphabet correctly before training it. These are controls using a known script, not a claim that Voynich is Hebrew or that we can translate it.
"""
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(header=header,rows=table_rows,fields=fields));print(dict(report=p.as_posix(),primary=status))
