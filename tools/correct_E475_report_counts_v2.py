from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import seal
old=Path('reports/E475_KNOWN_TEXT_UNIT_EXPANSION_INFERENCE_REPORT.md')
summary=Path('results/E475/v1/summary.json')
audit=Path('results/E475/v1/independent_inference_audit.json')
s=load(summary);counts=collections.Counter((v['control'],v['status']) for v in s['case_rows'])
assert counts['missing_true_expansion','COMPLETE']==8
assert counts['missing_true_expansion','CENSORED']==4
original=old.read_text(encoding='utf8')
assert 'nine completed with no fit and three were censored' in original
report='reports/E475_KNOWN_TEXT_UNIT_EXPANSION_INFERENCE_REPORT_v2.md'
corrected=original.replace('nine completed with no fit and three were censored',
                          'eight completed with no fit and four were censored')
corrected=corrected.replace('# E475 — Exact word clues recover simple keys, but compound keys remain underdetermined',
 '# E475 — Exact word clues recover simple keys, but compound keys remain underdetermined\n\nEdition v2 corrects one prose count in the missing-answer controls: eight complete, four censored. The original report and all experimental outputs remain unchanged. This was a reporting arithmetic error, not a rerun or change of search results. [Original edition](E475_KNOWN_TEXT_UNIT_EXPANSION_INFERENCE_REPORT.md).')
assert not Path(report).exists();Path(report).write_text(corrected,encoding='utf8')
o=Path('results/E475_COUNTS_V2');o.mkdir(parents=True,exist_ok=False)
dump(o/'counts_correction.json',dict(status='pass_documentary_correction',
 complete_missing_answer=8,censored_missing_answer=4,original_report_preserved=True,
 original_report_sha256=sha(old),outputs_unchanged=True))
bindings={v.as_posix():sha(v) for v in [old,summary,audit]}
print(dict(sealed=seal('E475_COUNTS_V2',report,
 'E475 report edition v2 corrects one missing-answer prose count to eight complete and four censored. Original report and all experiment outputs preserved; conclusions unchanged.',
 ['tools/correct_E475_report_counts_v2.py'],
 'Documentary count correction derived from immutable audited E475 outputs',bindings)))
