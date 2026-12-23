"""Render the immutable literal record into a plain-language Markdown report."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
o=read('results/E818/v1/observations/98_observation.json');a=read('results/E818/v1/independent_audit.json')
assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['confidence_counts']=={'HIGH':71,'MEDIUM':5,'LOW':1,'UNREADABLE':0} and a['checked_bindings']==206
text='''# E818 — Planetary table recorded with six uncertain labels

18October2026 local. Registered497300031; qualifiedfreeze0cd2ca1de before newPNG
decode/one deliberate known-development repeat. CLOSED; mechanical provenancePASS.

## Plain-language explanation

**Question.** The fourth rule says that a mark's kind and position change the
category represented by a planetary sign. What exactly are the labels in its table?

**Approach.** Revisit only the already known table page once, preserve all77entries
and their confidence, and distinguish literal reading from later interpretation.
Use the existing full-page image in its supplied sideways orientation. No crop,
rotation, enhancement, OCR, rerender or second attempt.

**Findings.** All77cells were recorded:71HIGH,5MEDIUM,1LOW. The table contains seven
base labels and70variant labels. Six variant labels have unresolved spelling or
punctuation. A future restricted symbolic control can use64HIGH variant records;
the other six must remain uncertain/refused, not repaired with familiar words.

**Limitations.** HIGH is one observer's confidence under explicit transcription
conventions, not independent historical certification. No physical sign extraction
or exact vowel-slot coordinates were recovered. The table is known development
data, not a blind prediction or a second witness. It provides no Voynich values,
language, word reading or historical transmission.

**Next step.** Separately register a small forward model of the fourth rule's
symbolic selectors and test it against these fixed known records, including refusal
on every uncertain cell. Preserve the distinction between that finite source
control and a physical encoder or manuscript decipherment. Physical slot grounding
and missing rules1–3 remain separate unresolved dependencies.

## Literal table

Rows are interpreted from E817PDF97's explicit fourth-rule categories. This is
an ordinal documentary alignment, not measured XY or pixel ownership. Longs→s,
ligatures→component letters, linewraps joined; u/v and readable punctuation retained.
No abbreviation expansion, spelling modernization, species or synonym substitution.
Unmarked entries HIGH; `[MEDIUM]` and `[LOW]` remain provisional literal strings.

'''
names=[o['table_cells'][c*11]['literal'] for c in range(7)]
text+='|Row/category|'+'|'.join(names)+'|\n|---|'+'|'.join(['---']*7)+'|\n'
categories=['0 base','1 day','2 metal','3 body member','4 colour','5 age','6 nature','7 stone','8 tree','9 beast','10 bird']
for row,name in enumerate(categories):
    entries=[]
    for col in range(7):
        x=o['table_cells'][col*11+row];entries.append((x['literal'] or 'UNREADABLE')+(' ['+x['confidence']+']' if x['confidence']!='HIGH' else ''))
    text+='|'+name+'|'+'|'.join(entries)+'|\n'
text+='\n## Preserved uncertainty\n\n'
for x in o['table_cells']:
    if x['confidence']!='HIGH':text+='- Column'+str(x['column'])+'/row'+str(x['row'])+' ('+x['confidence']+'): '+x['uncertainties'][0]+'\n'
text+='''
No re-view was used to settle these. Glyph stroke forms/modifier shapes were not
traced. Bottom prose was not newly transcribed as an independent rule. The table's
associations are source claims; their cultural, medical or natural-history truth
was not tested and no advice follows from them.

## Provenance, correctness and exposure

RawE814data/raw/external_methods/E814/01_entity.bin,67216752bytes/105PDFpages,
SHA256650f47ec6d81942beb35be55ea5a534ff7872601453a11d2d58843b450f4aced.
Exact original E815PNG98,1448x2428/216dpi,
SHA256d86be41d3ec0a463d771be8074e8d1b7b1722a8e25a9e837da740632f28b2433.
Fresh known-hash/page lookup then completedE816/E817/exposure review before
registration. Old bounded index unmatched was not treated as novelty or absence.

42source-free finite checks,8actual checker-function synthetic stages and3real
owned-process success/failure/timeout controls passed before107selected runtime
hashes were frozen. Synthetic records/history/guards do not represent actual
views or independent paleographic review. Complete/uncertain/truncated,corruptPNG,
wrongdimension,pending/missingobservation andbadpriorhistory paths were exercised.
No qualification failure occurred. Separate pre-view child verified raw/PNG/seal,
priorE816complete98reading/currentexposure ledger and fullPNGdecode; terminalguard
before sole intent/view. Separate final checker verified206bindings, all77strict
indices/order/confidence records and exact uncertainty counts. Everyactual owned
child ended; required guards clean/no storage event.

P0PASS_SCOPED_PROVENANCE; P1TABLE_RECORDED_WITH_UNCERTAINTY;
P2ONE_KNOWN_DEVELOPMENT_REPEAT; P3FULL_ENCODER_NOT_READY.
No all77HIGH success claimed. Mechanical checks do not certify semantic truth.

One repeated visual event/zero newdistinct/zero acquisitions or rendering. Combined
1602file:oneacquisition/24successfuldistinct/25attemptedpages/26visualevents,
page98twice; priorunread4 preserved;9–88(80pages)unrendered/unviewed. Sourcecopy2/
physicalcollationUNKNOWN; later1638/1639file remains separate. E815stop/E816NOT_READY/
E817missing1–3/E813andE758negative scopes unchanged. TenhistoricalP0partials unchanged.

No native/protected/CATMuS/DCS/dictionary body, fullencoder or native trial.
Project-local CPU/artifacts/cache/TEMP, raw/checksums/witnesses/uncertainty/frozen
results/exposurelogs preserved; LFS/commitmapping unchanged. Ignoredraw local,
clonepayload not promised. No cloud/reset/push/publication/contact. Latest95%
remaining/goalACTIVEtoward29%. Plain-language report/state/seal locallycommitted.
'''
with (R/'reports/E818_WILLIS_PLANET_TABLE_TRANSCRIPTION_REPORT.md').open('x',encoding='utf8') as f:f.write(text)
print('Report written from frozen observation; no source image read.')
