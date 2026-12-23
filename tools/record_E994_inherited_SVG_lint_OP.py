from pathlib import Path
import sys,subprocess,re,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
receipt='logs/operational_lint/E994_audit_v2_release_v1/receipt.json';r=read(receipt);target='papers/component_cipher_controls/v0.17/compatibility_counts.svg';prior='papers/component_cipher_controls/v0.16/compatibility_counts.svg';assert r['returncode']==2 and r['issue_count']==921 and r['paths']==[target]and(R/target).read_bytes()==(R/prior).read_bytes()
for d in r['raw_outputs'].values():assert sha(d['path'])==d['sha256']and(R/d['path']).stat().st_size==d['bytes']
issues=[]
for line in (R/r['raw_outputs']['stdout']['path']).read_bytes().decode('utf8').splitlines():
 m=re.fullmatch(r'(.+):(\d+): (trailing whitespace|new blank line at EOF|space before tab in indent)\.',line)
 if m:assert m.group(1)==target;issues.append(dict(line=int(m.group(2)),kind=m.group(3)))
 else:assert line.startswith('+')or not line.strip()
assert len(issues)==921
commit=subprocess.run(['git','log','-1','--format=%H','--','data/metadata/E994_audit_code_freeze_v2.json'],cwd=R,capture_output=True,text=True,check=True).stdout.strip();assert subprocess.run(['git','show',commit+':'+target],cwd=R,capture_output=True,check=True).stdout==(R/target).read_bytes()
rest=subprocess.run(['git','diff',commit+'^',commit,'--check','--','.',':(exclude)'+target],cwd=R,capture_output=True);assert rest.returncode==0 and not rest.stdout
folder=R/'logs/operational_lint/E994_inherited_SVG_exception_v1';folder.mkdir(exist_ok=False)
for name,data in [('remaining_text_stdout',rest.stdout),('remaining_text_stderr',rest.stderr)]:(folder/(name+'.bin')).open('xb').write(data)
write('data/metadata/E994_inherited_SVG_whitespace_exception.json',dict(utc=now(),status='PASS_ALL_OTHER_AMENDMENT_TEXT',already_committed_before_lint_nonpass_resolved=True,amendment_commit=commit,original_lint_receipt=receipt,original_receipt_SHA256=sha(receipt),original_returncode=2,exceptions={target:dict(SHA256=sha(target),byte_identical_prior=prior,prior_SHA256=sha(prior),issue_count=921,issues=issues)},all_other_amendment_text_default_lint_returncode=rest.returncode,raw_source_lines_not_displayed=True,no_bytes_trimmed_or_gitattributes_changed=True,reason='Exactly inherited required-preserved SVGfigure; scoped byte/hash exception only, original lint nonpass and premature commit sequence retained'))
report='reports/E994_INHERITED_SVG_WHITESPACE_ADDENDUM.md';text='''# E994 — Preserved figure and scoped whitespace exception

## Plain-language explanation

**Question.** Does the inherited SVGspacing lint change the research evidence?

**Approach.** Preserve the original lint return, compare the copied figure with
the prior paper byte for byte, and check every other amendment file under the
normal whitespace rules without displaying captured source lines.

**Findings.** The921warnings concern only the unchanged inherited SVG. All
other amendment text passes. The amendment was committed before that nonpass
was resolved; this ordering error is retained explicitly in the receipt. A
narrow hash-bound exception preserves the original figure, not a global lint
disable or a rewritten passed check. No scientific value/figure changed.

**Limitations.** The original lint return remains nonzero; byte identity is
not scientific validation of the old figure. Its scope remains its original
experiment, not a new alignment result. No source/holdout/meaning claim follows.

**Next step.** Keep this exception with the inherited artifact, check all new
completion text, and gate subsequent commits on the actual lint outcome.
''';(R/report).open('xb').write(text.encode());print('E994 inherited SVGbyte identity and scoped921issue exception recorded; all other amendment text passes, original nonpass retained.')
