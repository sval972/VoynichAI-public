from tools.E1002_assessment import NAMES
def render(a,result,assessment):
 text='''# E1002 — Proposed character-control documentation window

## Plain-language explanation

**Question.** Does one fixed README window describe individual-character image
instances, several human drawers and named dataset partitions?

**Approach.** Open only the proposed literal README address once. Preserve the
original managed return and inspect exactly its first4096scalars, without
following links or opening data. Two separate frame/window readers check the
same bytes. One observer assesses explicit statements in the retained window.

**Findings.** '''
 if result['prediction_pass']is None:text+='No documentary source assertions were assessed; this question remains unknown.'
 else:text+='The three-source-assertions criterion is '+str(result['prediction_pass'])+'. Visible support flags are '+str(result['support'])+'. These are assertions of the visible source, not verified annotation facts.'
 text+='''

**Limitations.** A managed return is not raw provider HTTP/README bytes, provider
authentication, stable repository history, rights or independent corroboration.
The proposed master URL is mutable and the source identity remains conditional.
Unshown text stays closed; missing window support is not absence from the whole
work. Two readers and one semantic observer are not independent documents or
annotators. A task-defined character is not a physical stroke, grapheme, pigment
mask, historical/native unit or translation. No image, label or partition data
was opened, so no split, drawer independence, annotation quality or native
comparability has been established by this documentary result.

**Next step.** Preserve this exact source window and outcome. Any useful candidate
still needs separate version/rights/input-role/annotation/uncertainty review and
new registration before acquisition or pixels. Unsupported/unavailable material
must not trigger another path, branch, host, query, source copy or larger window.
Do not use this result to qualify H012or a native image analysis.

## Evidence boundary

The complete managed source is exposed DEVELOPMENT/potentially pretrained and
conservatively quarantined; native-example membership NOT_VERIFIED. No claim of
zero incidental public-native exposure, pristine evaluation, corpus/physical
control admission, feature/statistic/model fit, calibration or role reassignment.
E912/E930/E948physical limits, E751independent-evidence requirement, E1001unknown
41-symbol overlap and E999/E1000closed locator branch remain unchanged. Preserve
raw checksums, versions, separate witnesses, all27originalpartials/absences,
47/28/26split/exposure/exclusions, LFS and historical commit mapping.

No source code executed or external links followed. All artifacts/TEMP local;
no push/publication/contact/cloud/install/reset. No native language, key,
meaning, cipher family or decipherment is established.
'''
 if result['prediction_pass']is not None:
  text+='\n## Visible source assertions\n\n'
  for name in NAMES:
   e=assessment['evidence'][name]
   text+='- '+name+': '+('supported: '+e['paraphrase']+' (window scalars '+str(e['start'])+'..'+str(e['end'])+').'if e is not None else'not explicitly supported in this fixed window.')+'\n'
 return text
