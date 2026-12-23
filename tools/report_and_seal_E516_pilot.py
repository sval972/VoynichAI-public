from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E516_preregistration.json');f=load('data/metadata/E516_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E516/v1/summary.json');a=load('results/E516/v1/independent_pilot_projection_audit.json');assert a['status']=='pass';check_guard('E516_STRICT_CONTEXT_PILOT');check_guard('E516_PILOT_SELECTION_AUDIT');report='reports/E516_STRICT_CONTEXT_PILOT_REPRESENTATION_REPORT.md'
Path(report).write_text(f'''# E516 — A conservative context pilot view is frozen

The pilot retains all 522 blocks where the provider's comment text exactly matches the reconstructed outer FORM sequence. It contains {s['surface_FORM_tokens']:,} outer FORM tokens and {s['literal_codepoints']:,} literal codepoints from seven of the eight fixed training files, covering {s['source_family_groups']} role groups. These are dependent, selected source probes rather than a representative corpus or independent trials. The empty eighth source remains in the ledger.

Every block has an explicit disposition. Twelve differing layers, one structural refusal, the documentary-only source and all separators remain recorded. Selected strings, source/version identities, family groups and line ordinals are unchanged; no cleanup, lemma replacement or repair. Each block is a separate segment, so no model may silently connect across omitted text, refusals or chapter boundaries. Raw source files and all prior layers remain intact.

Independent selection and identity/string checks pass after output freeze. This is a reversible, declared derived representation. Exact agreement between fields from one provider does not independently certify complete original spelling or grammatical truth. The policy may omit valid material, including a visible outer token whose internal analysis has an unknown form. No corpus role is reassigned and no protected values, known-control text or native data enter the pilot. Storage guards are clean.

Next qualify correspondence between this corpus representation and the known reference's writing system, audit overlap, and freeze a small probabilistic scorer before inspecting candidate scores. Original reference scope and literal `[missing?]` uncertainty remain explicit. No prior has been trained, no language has been selected for Voynich, and the closed six-word mapping family is unchanged.

## Plain-language explanation

**Question.** Which source strings can we use without inventing connections across missing or inconsistent words?

**Approach.** We kept every exact agreement between the two displayed text layers and recorded every other case separately.

**Findings.** There are 522 usable pilot segments. None is joined to another across a gap or excluded block.

**Limitations.** Agreement within one source is not independent proof of the original text. This is a small, conservative training view, not a ready decoding model.

**Next step.** Check script conversion and source overlap, then test a frozen context scorer on known correct and deliberately wrong readings.
''',encoding='utf8')
dump(Path('results/E516/retention_validation.json'),dict(status='pass_strict_context_pilot_projection',segments=522,surface_FORM_tokens=s['surface_FORM_tokens'],literal_codepoints=s['literal_codepoints'],source_family_groups=s['source_family_groups'],excluded_layers_retained=True,prior_not_trained=True,no_control_or_protected_values_added=True))
print(dict(sealed=seal('E516',report,'E516 strict context pilot keeps522exact-layer segments with all exclusions/boundaries retained; independent identity/string auditpass. No prior fitting/control/protected/native values.',[],'Conservative declared external TRAIN context view, not linguistic or historical truth',bindings)))
