from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E189/v1');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');p=Path('reports/E189_PIXEL_RUNTIME_QUALIFICATION_REPORT.md');assert not p.exists()
t='''# E189 — Fixed CPU CTC and GPU pixel arithmetic agree with direct calculations

2026-10-04. Source-free numerical qualification of small fixed cases. No reader trained and no manuscript content used.

## Question and fixed runtime

Can an isolated PyTorch pixel path use this machine's GPU while retaining a checked CPU CTC objective? OfficialPyTorch2.6.0+cu124 wheels and documents are preserved with SHA256, environment version list and actual device inventory. The GTX1070 reports compute capability6.1, included as sm61 in the installed build. This is a pinned compatible candidate demonstrated by the fixed operations, not a newest-version recommendation or a guarantee for every kernel.

OneCPUthread, deterministic algorithms, deterministiccuDNN, benchmarkoff and TF32off are fixed. CPUdoubleCTC receives logits from CPU or GPU pixel operations; gradients return across that device transfer. CUDACTC itself is unused and unqualified. No external models, weights, pickle checkpoints, systemdriver changes or globalinstall occur.

## Finite CTC checks and policy difference

| Case | Frames | Target length | CPUdouble CTC loss | Maximum loss/gradient difference |
|---|---:|---:|---:|---:|
'''
for z in s['ctc_cases']:
 if z.get('expected_infeasible'):continue
 t+='| '+str(z['case'])+' | '+str(z['frames'])+' | '+str(len(z['target']))+' | '+f"{z['loss']:.12e}"+' | '+f"{z['maximum_difference']:.12e}"+' |\n'
t+='''
All11finite32-class loss/full-gradient comparisons match both qualifiedNumPy engines within1e-10. Targets cover empty, singles, repeated symbols, class31 and a strongblankbias. The12thcase has2frames but a repeated2-symbol target, which needs3frames. BothNumPy engines reject it. PyTorchreturns infinity withzero_infinity=False, whilezero_infinity=True turns both loss and gradient tozero. This namedAPI difference could hide an invalid sample if used silently; future training must explicitly check feasibility and keep the defaultinfinity behavior, rather than treating erased loss as successful learning.

## Pixel-to-CTC differentiation

A fixed tiny convolution1→2channels,3×3kernel,padding1,stride(1,2), tanh and linear32output processes invented4×6pixels. Opaque repeated-symbol andemptytargets use the same normalized objective as the research reader. DirectNumPypixel loops/explicitCTCgraph calculate convolution, logits, loss, inputgradients andfourparametergradients independently ofPyTorchautograd.

| Chain | Device | Precision | Maximum reference difference | Frozen tolerance |
|---|---|---|---:|---:|
'''
for z in s['pixel_chains']:t+='| '+z['id']+' | '+z['device']+' | '+z['dtype']+' | '+f"{max(z['differences'].values()):.12e}"+' | '+f"{z['tolerance']:.12e}"+' |\n'
t+='''
All six chains pass. Maximum acrossdoublefinite/pixelchecks is2.55351295663786e-15; maximumGPUfloat32 pixel discrepancy is1.488462286758363e-7, below the fixed1e-5limit. These results do not justify relaxing earlierE177numerical gates or establish exact equality between allGPU/CPUoperations. The fixedgrid has no optimizer, recurrent layer, full-size reader, batching or mixedprecision.

## Verification and scope

12scientific fixtures passed, including finite-difference checks at sixparameter andthreeinputcoordinates. Verification reconstructs11finiteCTCcases, oneinfeasiblepolicycase andsixpixelchains, checking64storednumericarrays. It separately invokeslibraryoperations without importing the driverchainwrapper, recomputesGPUresults within the frozen tolerance, and checks everystoredarray against the qualified directreference. The samePyTorchbinary/referencefixture modules are shared; this is cross-implementation arithmetic plus re-execution, nottwoindependentGPUlibraries. All14,150priorsealed file checks pass, and rawofficialwheelhashes remain unchanged. Guards report no newstorageerrors. Primarynumericalgrid took under1second after imports/hashchecks; verificationguardcompletedinabout31seconds. CUDApeakallocatedtensor/workspace memory wasabout67MB; driver/context memory is additional.

Installation artifacts remain insideVoynichAI:2.54GBrawdownloads/4.69GBenvironment pluscache. Rawwheels are locallypreserved withhashes and excluded fromGitpayload; code/protocol/records are committed. GPUmath acceptance applies only to the declaredsmallcases and CPUCTC boundary. Historical/nativeglyph labels, geometry, support, language and meaning remain unresolved.

## Plain-language explanation

**Question.** Can we safely rely on the new image-calculation software to do the arithmetic we need, including using your GPU?

**Approach.** We gave it small invented arrays whose calculations could be checked independently. We compared its answers and learning gradients with direct calculations, first on CPU and then on GPU.

**Findings.** The fixed checks agree closely. We also confirmed that one software option can hide an impossible training example by giving it zero error. Future training will explicitly reject those examples.

**Limits.** Correct arithmetic is only a prerequisite. No reader has been trained in this experiment, no manuscript symbols have been interpreted, and larger models still require their own checks.

**Next step.** Register a source-free comparison that separates pixel features from training on varied widths and gaps. Keep all four models and negative results, verify the saved training states and only then consider a new historicalFIT contract.

[Protocol](../experiments/E189_pixel_runtime_protocol_v1.md), [validation](../results/E189/v1/validation.json), [allnumericresults](../results/E189/v1/summary.json), [nextdesign](../experiments/E190_design_brief.md). APIreferences: [officialinstallation options](https://docs.pytorch.org/get-started/previous-versions/) and [CTCLoss2.6](https://docs.pytorch.org/docs/2.6/generated/torch.nn.CTCLoss.html); rawresponses andwheelSHArecords preserved locally.
'''
p.write_text(t,encoding='utf-8');lines=[x.split('|')[1:-1] for x in t.splitlines() if x.startswith('| ') and not x.startswith('| Case') and not x.startswith('| Chain')];expected=[]
for z in s['ctc_cases']:
 if not z.get('expected_infeasible'):expected.append([str(z['case']),str(z['frames']),str(len(z['target'])),f"{z['loss']:.12e}",f"{z['maximum_difference']:.12e}"])
for z in s['pixel_chains']:expected.append([z['id'],z['device'],z['dtype'],f"{max(z['differences'].values()):.12e}",f"{z['tolerance']:.12e}"])
assert [[x.strip() for x in line] for line in lines]==expected and len(lines)==17
for link in re.findall(r'\]\(([^)]+)\)',t):
 if '://' not in link:assert (p.parent/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_and_table_audit_sha256=sha(__file__),rows_verified=17,numeric_cells_verified=56,scientific_verifier='tools/verify_E189_pixel_runtime_qualification.py'));print(dict(report=p.as_posix(),rows=17,cells=56))
