from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E469_preregistration.json');f=load('data/metadata/E469_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E469/v1/summary.json');a=load('results/E469/v1/independent_capacity_audit.json');assert a['status']=='pass';check_guard('E469_LABEL_CAPACITY');check_guard('E469_LABEL_AUDIT');report='reports/E469_PERIPHERAL_LABEL_CAPACITY_CONSTRAINT_REPORT.md';table='| Panel ID | Distinct complete qualified strings lower bound |\n|---|---:|\n'
for key,value in s['panel_distinct_lower_bounds'].items():table+='| '+key+' | '+str(value)+' |\n'
Path(report).write_text('''# E469 — Peripheral labels exceed simple fixed month or numeral code capacities

P1/P2/P3pass within the precise literal-code models. All194originalsource loci retained;99complete plain literal-equal pairs from the unchanged E352policy supply93distinctwholelabelstrings. Other95remain explicitly unqualified, not silently repaired or omitted from the source ledger. EightpanelIDs represent onlytwoalreadyexposedTRAINphysicalgroups, E329excludedconfirmation.

'''+table+'''
Each observed panel has at least7distinctqualifiedcodes, contradicting M1oneconstantfullcodeperpanel. Pooled93exceeds M2twelve/M2bthirteen/M3thirty/M3bthirty-onefixedcodecapacities. These necessary constraints refute only a context-free full-label repertoire with one fixed literal encoding per value, no extra qualifiers, glyph variants or context state. No label is assigned a month, number, star or meaning.

This tests PERIPHERALlabel-format records, not central captions. It does not refute the user's calendar/illustration idea, calendars generally, month names written elsewhere, compoundmonth-plus-number labels, inflection, variable/allographic encoding or object/star names. Label-role assignments and exact handwriting identity remain unresolved. Under a correct consistent lossless regrouping, whole-string equality would remain; deliberate glyph-merging or genuinely different surface forms for the same meaning fall outside this fixed model. Typed correlated witness agreement is not independent physical confirmation.

Six fixtures pass. Independent source-readiness predicates reconstruct all194records,99qualifications/95rejections, exact fullstrings/sourceindices and everycapacity bound. No token splitting, prefix deletion, source change, page-selection or glyph merging; multi-token labels stay complete. Completed outputs bound before audit. Producerbody0.17seconds, guards3.27/3.09seconds, clean physical events. No new images/native/protected values, model/GPU/Azure/network/contact/publication/reset. No novelty or family-wide language rejection claim.

Inference: future name/number tests should keep explicit compound/stateful role alternatives rather than assign every peripheral word to a month or a small fixed numeral vocabulary. A low capacity count would not have confirmed meanings; exceeding the capacity is a conditional falsifier. More complex models still need independently secured image/inscription associations and known-answer/false-fit controls.

Next consider a separately frozen page-affix plus shared-value-code model as a narrow compound-label alternative, with every common-prefix/suffix choice enumerated and no arbitrary per-label rewrite. Independently continue controlled multi-character unit/key inference before native semantic fitting. H013remains active/untested as a general picture-to-name hypothesis.

## Plain-language explanation

**Question.** Could the words around these diagrams be only fixed month names or a small fixed set of numbers?

**Approach.** We kept whole labels from two agreeing transcriptions and counted distinct codes, retaining every unclear record separately.

**Findings.** The99qualifiedlabels contain93differentcodes. Each panel also contains several distinct codes. That is too many for the simplest fixed12/13month or30/31number repertoires.

**Limitations.** We have not identified any word's meaning, and the handwritten readings are not independently established. Central month captions, compound labels, spelling variants and more complex codes remain open. This does not reject your broader calendar suggestion.

**Next step.** Test specific compound-label rules and seek secure picture-to-inscription links before using familiar names as decoding anchors.

[Protocol](../experiments/E469_PERIPHERAL_LABEL_CODE_CAPACITY_PROTOCOL.md), [summary](../results/E469/v1/summary.json), [source/capacity audit](../results/E469/v1/independent_capacity_audit.json).
''',encoding='utf8');dump(Path('results/E469/retention_validation.json'),dict(status='pass_necessary_literal_capacity_constraints',full_loci=194,qualified=99,distinct_lower_bound=93,narrow_constant_month_numeral_models_refuted=True,central_caption_or_general_calendar_hypothesis_refuted=False,manual_views=0,new_native_values=0));print(dict(sealed=seal('E469',report,'E469peripheral99qualifiedlabels yield93distinctcodes, eachpanel7–22types; narrowconstant12/13/30/31code models contradicted, notcentral captions orH013generally.6fixtures/full194source audit pass.', ['tools/E469_label_capacity.py','tests/test_E469_label_capacity.py'],'Conditional peripheral-label code-capacity falsifiers with semantic and source uncertainty',bindings)))
