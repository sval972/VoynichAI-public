from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
p=Path('experiments/ROADMAP.md');a=Path('logs/project_state_archives/ROADMAP_pre_E648_live_strategy_refresh.md');assert not a.exists();shutil.copyfile(p,a);t=p.read_text(encoding='utf8');cut=t.index('Previous exact state/roadmaps')
prefix='''# Current research roadmap

1. E64432multi-expansion controls diagnose an information gap: blind10P/22U,
   supplied lengths32P, all64compilations complete. All returned observed teacher
   assignments agree. This is computational calibration, no manuscript reading.
2. E646length-cube proofs qualify71568questions/13019exclusions; E647proposer
   qualifies36784questions. E648loop all8696small parent answers agree; active
   32blind controls require all32P before native use. Preserve clock-boundary
   failure and v2fix; current70fixtures/1400stress trials pass. No altered control
   budgets or favorable rerun. Inspect audited traces before choosing next work.
3. E648failed gate means NO native application. One bounded frozen-trace
   diagnostic, then reassess independent constraints; avoid endless cap/solver
   changes. A pass would still require fresh known controls with new words/keys
   before a calibrated-scope native pilot. Conditional note is fixed before
   full outputs: research/notes/E648_CONDITIONAL_NEXT_STEPS.md.
4. Native broad18ordinary8unionP/8U,formal16U;members18P/238U. Broad42allU.
   All16stored18group key cylinders fail42, not whole families. Restricted K1
   child12I/4U at both sizes,192I/64Umembers per size;K0allI. All224old fixed
   six-word proposals fail18. No whole language or actual reading established.
5. H012/H013remain unestablished. LR074reconciles already-retained1vhandwriting
   with the later1rornament, so no repeated catalogue retrieval is needed merely
   to acknowledge that old coarse reference. Physical bodies/attachments and
   inscription-object ownership remain uncertain. Failed gates/closed native
   optical budgets remain; new evidence needs its own independent justification.
6. Internal v0.12saved with27source-bound additions/1065inherited definitions;
   all earlier versions preserved, unpublished. Novelty/rights/authorship/review
   unresolved. No contact or release. Next synthesis follows new audited evidence.
7. Continue current allowance to slightly below30%remaining; latest24%used/
   76%remaining,3reset credits unused. High effort; no assistant reset. All files
   local. Stop all research on physical Disk154/NTFS140; no GPU/Azure provisioned.

'''
p.write_text(prefix+t[cut:],encoding='utf8')
