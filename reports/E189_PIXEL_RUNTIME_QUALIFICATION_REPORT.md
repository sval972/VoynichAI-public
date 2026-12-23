# E189 — Fixed CPU CTC and GPU pixel arithmetic agree with direct calculations

2026-10-04. Source-free numerical qualification of small fixed cases. No reader trained and no manuscript content used.

## Question and fixed runtime

Can an isolated PyTorch pixel path use this machine's GPU while retaining a checked CPU CTC objective? OfficialPyTorch2.6.0+cu124 wheels and documents are preserved with SHA256, environment version list and actual device inventory. The GTX1070 reports compute capability6.1, included as sm61 in the installed build. This is a pinned compatible candidate demonstrated by the fixed operations, not a newest-version recommendation or a guarantee for every kernel.

OneCPUthread, deterministic algorithms, deterministiccuDNN, benchmarkoff and TF32off are fixed. CPUdoubleCTC receives logits from CPU or GPU pixel operations; gradients return across that device transfer. CUDACTC itself is unused and unqualified. No external models, weights, pickle checkpoints, systemdriver changes or globalinstall occur.

## Finite CTC checks and policy difference

| Case | Frames | Target length | CPUdouble CTC loss | Maximum loss/gradient difference |
|---|---:|---:|---:|---:|
| 0 | 1 | 0 | 3.509565432897e+00 | 6.938893903907e-18 |
| 1 | 1 | 1 | 3.640789312325e+00 | 6.938893903907e-18 |
| 2 | 2 | 2 | 7.553140005098e+00 | 4.440892098501e-16 |
| 3 | 3 | 2 | 1.020391463915e+01 | 8.881784197001e-16 |
| 4 | 4 | 3 | 1.162957324614e+01 | 1.110223024625e-15 |
| 5 | 4 | 0 | 1.452709505812e+01 | 2.553512956638e-15 |
| 6 | 3 | 1 | 8.423359753788e+00 | 3.885780586188e-16 |
| 7 | 5 | 2 | 1.500958660117e+01 | 1.498801083244e-15 |
| 8 | 6 | 4 | 1.687177735600e+01 | 1.221245327088e-15 |
| 9 | 5 | 3 | 1.384795664651e+01 | 2.553512956638e-15 |
| 10 | 6 | 0 | 0.000000000000e+00 | 6.402745207505e-34 |

All11finite32-class loss/full-gradient comparisons match both qualifiedNumPy engines within1e-10. Targets cover empty, singles, repeated symbols, class31 and a strongblankbias. The12thcase has2frames but a repeated2-symbol target, which needs3frames. BothNumPy engines reject it. PyTorchreturns infinity withzero_infinity=False, whilezero_infinity=True turns both loss and gradient tozero. This namedAPI difference could hide an invalid sample if used silently; future training must explicitly check feasibility and keep the defaultinfinity behavior, rather than treating erased loss as successful learning.

## Pixel-to-CTC differentiation

A fixed tiny convolution1→2channels,3×3kernel,padding1,stride(1,2), tanh and linear32output processes invented4×6pixels. Opaque repeated-symbol andemptytargets use the same normalized objective as the research reader. DirectNumPypixel loops/explicitCTCgraph calculate convolution, logits, loss, inputgradients andfourparametergradients independently ofPyTorchautograd.

| Chain | Device | Precision | Maximum reference difference | Frozen tolerance |
|---|---|---|---:|---:|
| cpu_float64_repeat | cpu | torch.float64 | 8.881784197001e-16 | 1.000000000000e-10 |
| cpu_float64_empty | cpu | torch.float64 | 1.332267629550e-15 | 1.000000000000e-10 |
| cuda_float64_repeat | cuda | torch.float64 | 8.881784197001e-16 | 1.000000000000e-10 |
| cuda_float64_empty | cuda | torch.float64 | 1.332267629550e-15 | 1.000000000000e-10 |
| cuda_float32_repeat | cuda | torch.float32 | 2.134291410272e-08 | 1.000000000000e-05 |
| cuda_float32_empty | cuda | torch.float32 | 1.488462286758e-07 | 1.000000000000e-05 |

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
