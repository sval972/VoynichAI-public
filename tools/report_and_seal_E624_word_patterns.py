from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','output_freeze']:b.update(load('data/metadata/E624_'+n+'.json')['bindings'])
verify_bindings(b)
for t in ['E624_WORD_PATTERN_QUALIFICATION','E624_INDEPENDENT_WORD_PATTERN_AUDIT']:check_guard(t)
a=load('results/E624/v1/independent_word_pattern_audit.json');s=load('results/E624/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5'])
p=Path('reports/E624_WORD_PATTERN_SUPPORT_QUALIFICATION_REPORT.md');assert not p.exists()
p.write_text(f'''# E624: reusable word-pattern alignment tables

## Plain-language explanation

**Question.** Can we stop rediscovering the same possible letter alignments
without changing which writing rules are allowed?

**Approach.** Words such as “aba” and “xyx” share a repetition pattern.
We solve each pair of word/observation patterns once, then rename the units
and symbols back literally. Each observation gets a table of every permitted
partial rule. A later search must find one rule compatible with all tables.

**Finding.** All8,696 small models and5,000 larger artificial cases pass.
An independent checker verifies272,652 literal word/raw pairs and1,499,520
full-key comparisons. There are2,444 distinct canonical pattern pairs and
206,046 cache hits. Twenty-seven fixtures pass. No table is truncated.

**Limits.** This qualifies an exact optimization, not a new decipherment.
We have not yet shown that it solves the hard controls or manuscript cases.
Missing units in a row remain unrestricted; they are not assigned a default.

**Next.** Run a separately registered blind known-control pilot. Only then
decide whether to apply these tables to the remaining native union models.

## Scope and exactness

Every local unit occurs in the word equation, so its code must be a substring
of the observed raw sequence. Local pattern enumeration therefore needs no
other atoms. Original global capacity is checked separately and never replaced
by the smaller local alphabet. A row remains an injective partial key, with
every literal raw-index/word-index support preserved. Ordinary completion
capacity does not imply formal unique decodability or identify a language.

All13,696 cases complete, including833 original-domain capacity failures.
The independent auditor imports neither the compiler nor E615. It enumerates
all length1/2 cuts for canonical and literal equations and all120/1,320 full
keys in the two small modes. Larger inventories up to37 and alphabets3/59/242
are checked through exact local cuts, never full large-key enumeration.
The scientific fixtures separately exercise L1, repeated units, literal
renaming, duplicate provenance, empty groups, bounds and resource censors.

Producer body {s['seconds']:.6f}s; audit body {a['seconds']:.6f}s, descriptive
CPU timings, not a native speedup benchmark. All terminal storage guards are
clean. Row, pair, cache and time limits preserve incomplete status; a partial
table cannot justify a negative shared-key decision.

No native search, protected-text/image exposure, vocabulary or code-bound
change, GPU, Azure, publication or contact occurs. No novel general table
algorithm, physical glyph identity, word meaning or decipherment is claimed.

Sources: [protocol](../experiments/E624_WORD_PATTERN_TABLE_PROTOCOL.md),
[audit](../results/E624/v1/independent_word_pattern_audit.json),
[summary](../results/E624/v1/summary.json).
''',encoding='utf8')
dump(Path('results/E624/retention_validation.json'),dict(status='pass_exact_unbound_word_pattern_tables',all_complete=True,models=8696,scale_cases=5000,fixtures=27,full_key_comparisons=1499520,no_native_search=True))
print(seal('E624',p.as_posix(),'E624all13696source-free cases/272652literal pairs/1499520full-key comparisons agree;2444patterns reused206046times,27fixtures. Blind known-control pilot next.',['src/statistics/word_pattern_support.py','tests/test_word_pattern_support.py'],'Exact local word/raw pattern-table compilation qualification, original capacity retained',b))
