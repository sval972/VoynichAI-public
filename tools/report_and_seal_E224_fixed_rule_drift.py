from pathlib import Path
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E224/v1');v=load(O/'validation.json');s=load(O/'summary.json');rows=load(O/'position_rows.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E224_fixed_rule_drift.py') and s['joint_generated_control']
for tag in ('E224_fixed_rule_drift_v1','E224_independent_fixed_rule_drift_v1'):check_guard(tag)
assert (v['fixtures'],s['packets'],s['positions'],s['prefixes'],s['hidden_state_paths'])==(14,781,60,56,32764)
table=[]
for initial in ('topic0','stationary'):
    for n in (0,1,2,12):
        z=next(r for r in rows if(r['alphabet'],r['initial'],r['time'])==('original',initial,n))['result']
        table.append('| '+initial+' | '+str(n)+' | '+f"{float(F(*z['topic_probability'][1])):.6f}"+' | '+f"{float(F(*z['word_probabilities'][0])):.6f}"+' | '+f"{float(F(*z['word_probabilities'][2])):.6f}"+' | '+f"{float(F(*z['degree_frequency_correlation_squared'])):.6f}"+' |')
p=Path('reports/E224_FIXED_RULE_DRIFT_CONTROL_REPORT.md');assert not p.exists()
p.write_text('''# E224 — Changing frequencies can coexist with fixed reversible rules

2026-10-04. All six generated-control gates pass. This is a constructed mathematical example, not a manuscript measurement or replication of unavailable paper methods.

## Question and fixed model

LR014's abstract review motivates separating changes in observed content from changes in encoding rules. Five opaque, recoverable payload IDs have fixed codewords aaa/aab/aba/abb/bbb. Every ordered sequence is recoverable by fixed-size decoding. These IDs are lossless artificial content, not natural-language words, meanings or a proposed Voynich alphabet.

A two-state latent topic follows the same transition probabilities at every step: [[3/4,1/4],[1/8,7/8]]. The topic-conditioned word probabilities are permanently [4,4,4,6,2]/20 and [3,4,5,6,2]/20. Starting in topic0 produces changing marginal frequencies; starting with the stationary mixture [1/3,2/3] does not. No code, transition, emission parameter, grammar or vocabulary changes with time. The initial-state distinction is explicit: the drifting run is not a stationary source.

## Observations and exact rationale

The population word graph has one-edit links and degree vector [2,2,2,3,1], forming one connected component. Across these five word types, covariance between degree and population frequency is always **1/25**, and squared Pearson correlation is at least **9/10**. These are expected population quantities, not measured finite-corpus statistics or p-values. We intentionally assign higher frequency to some better-connected codewords; this establishes possibility, not historical plausibility or how often such a system occurs.

With topic0 initial, topic1 probability at stepn is (2/3)*(1-(5/8)^n). Thus aaa decreases from1/5 toward1/6, aba increases from1/5 toward7/30, and expected b count per encoded word increases from13/10 toward4/3. All other code/transition parameters stay fixed. For an arbitrary mixture with topic1 probabilityp, squared correlation is 1/(1+p^2/4); stationaryp=2/3 yields9/10. Prefix-average frequencies obey the same expression with the average topic probability. These exact formulas explain the finite checks; the figures below are rounded displays only.

| Initial state | Step | Topic1 probability | aaa probability | aba probability | Squared degree-frequency correlation |
|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(table)+'''

Alphabet relabeling preserves adjacency, connectivity and type moments. The names of the two displayed symbols carry no identity or meaning claim.

## Verification

All **781** payload sequences of lengths0..4 independently decode to their exact ordered IDs. The verifier computes full edit distance rather than the production Hamming-one shortcut and independently checks graph connectivity and raw-moment covariance/variances. All **60** position rows and **56** expected prefix rows match independent hidden-state computations. It enumerates **32,764** short state paths, including zero-weight paths, and uses a separate recurrence for long cases100/1000. It imports no production model. All **14** scientific fixtures pass; both storage guards finish with no events.

The six gates cover reversibility, graph/label invariance, state/path/recurrence agreement, drift versus stationary control, correlation bound and exact prefix moments. No corpus, native/CAL/FINAL, fitted language model, actual temporal chronology, GPU, Azure, reset or publication is used. The code and all rational results, originals and input hashes remain sealed.

## Inference, limitations and next step

Fixed reversible rules can coexist with connected edit-word graphs, frequency-degree association and changing population word/glyph frequencies. Those broad descriptions alone therefore cannot establish copying without meaning or rule changes. This is not a claim that the full LR014 article relies on those descriptions alone: its detailed methods remain unexamined. Nor does this null match its unknown estimators, observed frequency magnitudes, corpus graph, directionality statistics, history or model comparisons.

Our construction changes a latent topic mixture under fixed transition rules; that distinction must remain explicit when discussing a dynamic production process. Actual historical models need untuned predictions and controls, source/chronology evidence, finite-sample measurements and recoverable unseen content. No native model is accepted or rejected here. Continue E223's shared-key control and then choose between additional information and optimizer tests using their verified failures.

## Plain-language explanation

**Question.** If word frequencies change through a document, must its writing or encoding rules have changed?

**Approach.** We built a small system whose rules never change and whose original artificial content can always be recovered. Its hidden topic evolves under one fixed rule.

**Findings.** Its word frequencies gradually change, and its similar-word network is connected with common words tending to have more neighbors. It still preserves the original content.

**Limitations.** This is an intentionally constructed example, not evidence that Voynich uses this system or that a particular article is wrong.

**Next step.** Use controls that separate changing content, changing rules and loss of meaning, while continuing known-answer decoder tests.

[Protocol](../experiments/E224_fixed_rule_drift_protocol_v1.md), [exact summary](../results/E224/v1/summary.json), [independent audit](../results/E224/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),numeric_facts=s,plain_language=True,population_not_finite_corpus=True,no_unexamined_paper_refutation=True))
n=seal('E224',p.as_posix(),'E224 fixed-rule generated drift null passes all6gates:781lossless packets/32764hidden paths/116exact rows/14fixtures. Connected word graph and covariance1/25/r²>=9/10 coexist with fixed code and changing topic mixture. No native or unread-paper replication/refutation. E223 shared-key experiment continues.', ['src/statistics/fixed_rule_drift.py','tests/test_fixed_rule_drift.py'],'source-free fixed reversible code with nonstationary initial-state topic drift, not native mechanism or full-paper replication')
print(dict(status='sealed',paths=n))
