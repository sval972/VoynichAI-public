from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E500_preregistration.json');f=load('data/metadata/E500_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E500/v1/summary.json');a=load('results/E500/v1/independent_swap_audit.json');assert a['status']=='pass' and s['admissible_swaps']==1;check_guard('E500_ALPHABET_SWAP_COUNTERMODELS');check_guard('E500_ALPHABET_SWAP_AUDIT')
report='reports/E500_ALPHABET_PRESERVING_SWAP_COUNTERMODEL_REPORT.md'
Path(report).write_text('''# E500 — One alphabet-preserving swap changes three words while every dictionary constraint still holds

P1/P2/P3 pass under the known-source model. All23,871unordered pairs of219actual unit values were exchanged once, with every other mapping fixed. Exactlyone swap remains compatible with all718word/dictionary constraints and changes a reading. Units58/59exchange literal valuesड/डं. At source index295,दण्डंbecomesदण्ड; at444and447the inverse change occurs. This is an oracle-informed countermodel, not a recovered native key or a claim about the words' intended meanings.

The entire target alphabet, injectivity, nonempty expansions and unweighted full-key CP-lengthcost415remain identical. Weighted decodedtext length changes by+1CP, which is explicitly retained; this does not prove every frequency/length/grammar prior is invariant. The result shows that exact dictionary membership and even the correct target-value alphabet cannot uniquely choose the actual key in this example. Context, orthographic relationships or independent anchors may distinguish it, but are not proved here.

Six fixtures pass. Frozen before independent scalar checks of all23,871decisions/23,885affected rows, plus all718memberships for the full countermodel. No production evaluator used by audit; literal operations shared. Original E499singleton-mechanism FAIL unchanged. Whole source, alphabet and tokenization preserved. Producerbody26.28seconds/guard29.48; auditguard25.54seconds, no physicaldiskerrors. No native/protecteddata, images, model changes, cloud or publication.

Next separate candidate existence from reading identity and source-model assumptions in the strategy. A bounded native compatibility experiment may now use the qualified solver, but its matches/exclusions must remain conditional on frozen dictionaries, unit routes and directions. Word fit cannot establish a language, sound value or translation. Do not alter this countermodel or earlier search caps to make the real key appear unique.

## Plain-language explanation

**Question.** Could two different keys still fit the whole known text if we even knew the correct alphabet?

**Approach.** We tried every exchange of two real key values, keeping the rest fixed.

**Findings.** One exchange changes three words, yet all words still belong to the dictionary and the alphabet stays exactly the same.

**Limitations.** This is a known-text demonstration. It does not identify Voynich's language or show that all decoding strategies fail; other evidence can distinguish alternatives.

**Next step.** Use dictionary fit as a constrained clue, then demand contextual or independent confirmation before accepting a decoding.
''',encoding='utf8')
dump(Path('results/E500/retention_validation.json'),dict(status='pass_alphabet_preserving_nonidentifiability_witness',pairs=23871,admissible=1,changed_words=3,unweighted_key_CP_cost=415,weighted_text_CP_delta=1,oracle_informed_not_inferred=True,no_native_translation=True))
print(dict(sealed=seal('E500',report,'E500 oneof23871actual-alphabetpair swaps preservesall718dictionaryconstraints whilechangingthreewords;cost415unchanged/weightedtext+1. Independentauditpass, no native key.', ['src/statistics/unit_value_swap.py','tests/test_unit_value_swap.py'],'Oracle-informed known-alphabet non-identifiability witness, not recovered code or historical language evidence',bindings)))
