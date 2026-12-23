from pathlib import Path
R=Path(__file__).resolve().parents[1];old=(R/'tools/check_E1037_staged_lint_OP.py').read_text();s=old.replace('E1037','E1038').replace(r'(?:qualification/.+|run)/[AB]_payload/[01](?:_stdout|_stderr)?\.bin',r'(?:qualification/.+|run)/[AB]_TRAIN\.bin');assert s!=old
(R/'tools/check_E1038_staged_lint_OP.py').open('x',encoding='utf8',newline='\n').write(s)
print('E1038 private exact selected-TRAIN-byte lint prepared; no source framing.')
