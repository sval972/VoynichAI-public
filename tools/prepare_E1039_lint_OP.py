from pathlib import Path
R=Path(__file__).resolve().parents[1];old=(R/'tools/check_E1038_staged_lint_OP.py').read_text();s=old.replace('E1038','E1039');a=s.index(" if re.fullmatch(");b=s.index('\n',a);s=s[:a]+" if re.fullmatch(r'results/E1039/v1/qualification/.+/[AB]_input\\.bin',p):"+s[b:]
(R/'tools/check_E1039_staged_lint_OP.py').open('x',encoding='utf8',newline='\n').write(s)
print('E1039 private exact owned-source-byte lint prepared; no actual TRAIN decode.')
