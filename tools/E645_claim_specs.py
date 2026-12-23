"""Prospective source selectors for a retrospective internal synthesis.

Values are bound only after E644's independent audits and seal. These selectors
are not new experiments or predictions of the ongoing calibration outcomes.
"""
ROWS=[
('C1066','results/E619/retention_validation.json',['native_cases_excluded'],'Fixed-word-map native cases excluded on the eighteen-group input'),
('C1067','results/E632/retention_validation.json',['groups'],'Observation groups in each larger model'),
('C1068','results/E632/retention_validation.json',['closed_native_fixed_key_cylinders'],'Stored native partial-key cylinders rejected by larger input'),
('C1069','results/E642/retention_validation.json',['child_counts_by_sample_K','18','1','IMPOSSIBLE'],'Confirmed K1child exclusions at eighteen groups'),
('C1070','results/E642/retention_validation.json',['child_counts_by_sample_K','18','1','UNKNOWN_CENSORED'],'Unresolved K1child cases at eighteen groups'),
('C1071','results/E642/retention_validation.json',['child_counts_by_sample_K','42','1','IMPOSSIBLE'],'Confirmed K1child exclusions at forty-two groups, including prefix implications'),
('C1072','results/E642/retention_validation.json',['child_counts_by_sample_K','42','1','UNKNOWN_CENSORED'],'Unresolved K1child cases at forty-two groups'),
('C1073','results/E642/retention_validation.json',['native_questions'],'Native completed-negative walks replayed under exact saved counters'),
('C1074','results/E642/retention_validation.json',['qualification_questions'],'Artificial completed-negative walks replayed under exact saved counters'),
('C1075','results/E641/v1/AUDIT/independent_native_sparse_audit.json',['best_parent_ordinary_by_sample','18','POSSIBLE'],'Broad ordinary native union positives at eighteen groups'),
('C1076','results/E641/v1/AUDIT/independent_native_sparse_audit.json',['best_parent_ordinary_by_sample','18','UNKNOWN_CENSORED'],'Broad ordinary native union unknowns at eighteen groups'),
('C1077','results/E641/v1/AUDIT/independent_native_sparse_audit.json',['best_parent_ordinary_by_sample','42','UNKNOWN_CENSORED'],'Broad ordinary native union unknowns at forty-two groups'),
('C1078','results/E640/retention_validation.json',['questions'],'Artificial finite-table questions for checkable-refutation qualification'),
('C1079','results/E640/retention_validation.json',['negative_proofs'],'Verified finite-table negative records in artificial qualification'),
('C1080','results/E640/retention_validation.json',['proof_nodes'],'Checked nodes across artificial finite-table refutations'),
('C1081','results/E638/retention_validation.json',['cases'],'Known source/sample cases recovered by sparse K1curriculum'),
('C1082','results/E637/retention_validation.json',['control_modes_each_sample','18','EXACTLY_ONE_DOUBLE'],'Earlier exactly-one-double teacher controls at each sample size'),
('C1083','results/E637/retention_validation.json',['control_modes_each_sample','18','ALL_UNARY'],'Earlier all-unary teacher controls at each sample size'),
('C1084','results/E643/retention_validation.json',['questions'],'Exact supplied-length source-free questions'),
('C1085','results/E643/retention_validation.json',['full_key_comparisons'],'Exhaustive model/full-key comparisons in exact-length qualification'),
('C1086','results/E644/v1/INPUT/independent_input_audit.json',['models'],'Multi-expansion known-positive constructed models'),
('C1087','results/E644/v1/INPUT/independent_input_audit.json',['teacher_counts','UD'],'Multi-expansion globally UDteacher keys'),
('C1088','results/E644/v1/INPUT/independent_input_audit.json',['teacher_counts','NONUD'],'Multi-expansion globally nonUDteacher keys'),
('C1089','results/E644/v1/INPUT/independent_input_audit.json',['all_true_equations'],'Literal intended equations verified across constructed controls'),
('C1090','results/E644/v1/COMPARISON/summary.json',['joint_attempted'],'Cases attempted in both blind and oracle-length conditions'),
('C1091','results/E644/v1/COMPARISON/summary.json',['blind_verified_positives'],'Verified blind ordinary positives on jointly attempted cases'),
('C1092','results/E644/v1/COMPARISON/summary.json',['assisted_verified_positives'],'Verified oracle-length ordinary positives on jointly attempted cases')]

def specifications():
    return [dict(id=i,source=s,path=p,description=d,operation='value') for i,s,p,d in ROWS]
