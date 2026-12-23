from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1];s=(R/'tools/close_E884.py').read_text(encoding='utf8').replace('E884','E885')
s=s.replace('checkpoint_selected_scopes_target1_v6_stream.py','checkpoint_selected_scopes_target1_v7_stream.py').replace("'OP_E885_registration_completion_v1'","'E885_registration_v1','OP_E885_parent_preparation_v1'")
s=s.replace('total_original_P0_partial_scopes=14','total_original_P0_partial_scopes=15').replace('184closed scopes/14originalP0partials','185closed scopes/15originalP0partials').replace('/184closed14P0partials','/185closed15P0partials').replace("replace('183 closed scopes;','184 closed scopes;'","replace('184 closed scopes;','185 closed scopes;'").replace('closed_scopes=184','closed_scopes=185')
a=s.index("Original registration wrote its preregistration");b=s.index("No actualrequest followed",a);c=s.index("Freeze{",b)
s=s[:a]+"E884's original prelaunch parent failure remains CLOSED PARTIAL, originalrun\nEMPTY/final-reading-sourcebytesABSENT/0GETs. This NEW scope qualified explicit\nparent/destination readiness before either scope mkdir/start/worker; guarded\nparent preparation completed before freeze and was checked again at permit\nand actualstart. Preflight{freeze['qualification_counts']['preflight']}cases\ninclude injected link/reparse indicators, not a live adversarial symlink race\nproof. No actual symlink was created in qualification. Freeze{"+s[c+len('Freeze{'):]
s=s.replace('8failure-stage cases, actual native hashes','8failure-stage cases, actual native hashes')
ast.parse(s);(R/'tools/close_E885.py').open('x',encoding='utf8').write(s);print('E885 closure support names new preflight and preserved E884partial')
