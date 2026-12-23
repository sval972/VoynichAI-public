from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E168/v1');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');S=load(O/'source_summaries.json');p=Path('reports/E168_LITERAL_EXPORT_REPORT.md');assert not p.exists();groups=['fit01','fit02','fit03','fit04'];h='| Source | Lines | Strings | Decoded characters | Eligible lines | Review candidates | Outside characters |';rows=[[z['source'],str(z['lines']),str(z['strings']),str(z['decoded_codepoints']),str(z['eligible_lines']),str(z['candidate_lines']),str(z['outside_occurrences'])] for z in S];table=h+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows);outside={}
for g in groups:
 for z in load(O/(g+'_inventory.json'))['inventory']:
  if z['declared']:continue
  n=z['codepoint']
  if n not in outside:outside[n]=dict(fact={k:z[k] for k in ('codepoint','label','unicode_name','category','editorial_delimiter')},counts={g:0 for g in groups},lines={g:0 for g in groups})
  outside[n]['counts'][g]=z['count'];outside[n]['lines'][g]=z['lines']
h2='| Export character | Unicode name | Category | FIT01 | FIT02 | FIT03 | FIT04 |';r2=[[z['fact']['label'],z['fact']['unicode_name'],z['fact']['category']]+[str(z['counts'][g]) for g in groups] for n,z in sorted(outside.items())];t2=h2+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in r2);candidate=load(O/'candidate_rows.json');refs='\n'.join('- '+g+': zero-based source line indices '+', '.join(str(z['line_index']) for z in candidate if z['source']==g)+'.' for g in groups if any(z['source']==g for z in candidate)) or 'No candidate row.'
text=f'''# E168: Literal training-export inventory

## Question and fixed scope

Which exact exported characters make the existing strict whole-line qualification selective, and are some excluded training rows candidates for documentary punctuation review? The audit uses only four already exposed E160 FIT XML sources, all 194 rows and their unchanged line contracts. [Protocol](../experiments/E168_literal_export_protocol_v1.md), [registration](../data/metadata/E168_preregistration.json) and [exposure](../data/metadata/E168_exposure.json) preceded inventory computation. No images were loaded, no labels or alphabet were repaired, no normalization was applied, and no model was run or fitted.

The current declaration accepts literal U+0020 space,27 Hebrew letter codepoints including five final forms,and U+FB4F aleph-lamed ligature. String CONTENT remains a whole exported line, never an inferred word. Multiple Strings are kept separate. Exact UTF8 byte offsets,original entity spelling/quotations,parsed codepoint order and unchanged eligibility accompany each source inventory. XML attribute processing by the parser is explicit; it is not Unicode canonical or compatibility normalization.

## Source coverage

{table}

These are descriptive frequencies in four selected training-page exports, not a representative historical Hebrew sample or a language fingerprint. Eligibility includes exactly-one-String and declared-letter requirements and does not certify supported physical glyphs. [Candidate rows](../results/E168/v1/candidate_rows.json) remain excluded under the original contract.

## Outside the current literal alphabet

{t2}

Counts include all Strings, including editorial or otherwise excluded rows. Official Unicode names/categories are pinned to database {s['unicode_database_version']}. They describe software codepoints, not the historical function, sound, drawing, original mark or transcription reliability. A Unicode punctuation character can be an editor's insertion, a filler/deletion marker or an abbreviation convention; it is not automatically an independently visible manuscript glyph. A letter-shaped exported sign can also be unresolved. We did not strip, expand, merge or map any of them.

The fixed candidate rule requires one String, at least one declared letter, some outside characters, every outside character in Unicode P* punctuation or Z* separator categories, and no literal editorial delimiter <>[]. Primary descriptive prediction: **{'PASS' if s['primary_pass'] else 'FAIL'}**, with {s['candidate_lines']} candidates. This names documentary questions, not accepted training examples. Exact references:

{refs}

## Interpretation and source-policy limits

[E099 source-policy review](E099_BIBLIA_POLICY_REPORT.md) records that the dataset preserves the aleph-lamed ligature and abbreviations, omits vocalization and marks some fillers/deletions; page3 explicitly describes colon for Sof Pasuk, a high point for interpunctuation/space filling, and apostrophe for abbreviation dots or line fillers. Its paper also describes standard-text alignment followed by manual correction. Those conventions do not establish the physical interpretation of every exported sign or treatment of atypical final forms. [E100 concordance](E100_MARKUP_CONCORDANCE_REPORT.md) observed particular markup in earlier pilot exports, without certifying a general glyph policy. Neither review permits changing this audit's labels or upgrading G3/rights gates.

E166's separate CAL qualification remains failed, with zero recognition scores. No CAL character inventory was examined here and no decision about its unknown signs follows from these FIT counts. Both CAL sources remain exposed evaluation material and cannot become pristine confirmation or fitting data. External FINAL,59 UNSELECTED,author-test and26nativeFINAL stay computationally closed. Hash checks read preserved prior bytes for integrity without parsing CAL content into this analysis.

The inventory can explain strict selectivity and motivate an explicit future export contract; it cannot establish real glyph fidelity or a Voynich reading. Dropping punctuation, converting presentation forms or guessing an outlying codepoint would change the scientific target. Such changes require documentary evidence and a separate frozen experiment, preserving the original failed endpoint.

## Verification and preservation

{v['fixture_tests']} fixtures pass, including entity/span order, invalid scalars, multiple-String preservation, no-letter rejection, editorial exclusions and absence of normalization/mutation. Independent DOM parsing rebuilt all194rows,{v['independent_DOM_attribute_and_raw_span_checks']} attributes/raw spans,{v['independent_character_counter_rows']} character counter rows and {v['independent_outside_position_checks']} exact outside-character positions, with all {v['candidate_rows_verified']} candidates and original eligibility verified. {v['prior_unique_hash_checks']} prior sealed paths pass. [Validation](../results/E168/v1/validation.json), [summary](../results/E168/v1/summary.json) and [source summaries](../results/E168/v1/source_summaries.json) preserve the results.

A source-free fixture initially assumed the wrong sorted position for a combining mark; [attempt001](../logs/E168_source_free_attempts/attempt001.md) and its original test source were retained. Selecting the specified codepoint fixed the assertion before any manuscript inventory. No source or category rule was changed. No GPU,Azure resource,download,publication or researcher contact was used.

## Next step

The [E169 design](../experiments/E169_design_brief.md) keeps these original FIT labels and tests a finer image representation against a fresh matched baseline. It follows the already drafted pre-CAL frontend proposal and does not use CAL signs or outcomes to fit or tune the model. A separate qualified source contract is still needed before claiming manuscript transfer. Documentary punctuation and glyph-policy review remains a separate research question.

## Plain-language explanation

Our reader currently accepts a small exact list of exported characters. A line containing a colon,editorial bracket or unfamiliar symbol is excluded as a whole instead of being silently cleaned up. We checked every training transcription to see precisely what that rule leaves out, keeping the original text and each character's location.

We found {s['candidate_lines']} excluded lines whose unfamiliar characters all fall into software punctuation or spacing categories and that contain no specified editorial brackets. That makes them candidates for checking the dataset's transcription rules; it does not mean we can safely include them or that each mark was drawn by the historical scribe. The tables also retain other unfamiliar symbols and differences between manuscripts.

This helps us understand a data-quality problem, not decipher Voynich or identify its language. The failed calibration attempt remains unchanged,and no calibration text was used to choose a new alphabet. Next we will test whether finer image detail improves the existing training reader, while preserving a separate need for trustworthy unseen-manuscript evaluation.
''';p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(source_header=h,source_rows=rows,outside_header=h2,outside_rows=r2,outside_aggregates=[outside[n] for n in sorted(outside)],candidate_lines=len(candidate)));print(dict(report=p.as_posix(),candidate_lines=s['candidate_lines']))
