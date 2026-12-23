_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can anonymous word boundaries recover a planted code?

**The recovery theorem works, but the condition for complete recovery failed at all eight word samples.** Even at 1,154 words the method recovered only 22 of 67 Fontenay types and 15 of 69 BnF types. Most internal letter boundaries could disappear under another unambiguous description of these same words. Removing spaces within continuous runs left almost no internal evidence.

16 December 2026. Exposed diplomatic fitting practice only. [Frozen method](../experiments/FREE_HULL_FIT.md) at 02064540b4, [proof and inventions](FREE_HULL_INVENTED.md), [source provenance](H003_WRITTEN_FRAME_CAPACITY.md). No held answers, new manuscripts or tests of language. The separately submitted fixed-budget study allows ambiguous books and remains unchanged.

## What the counts mean

The free hull supplies the coarsest code forced by the observations under unique decoding of every finite message. Its irreducible units form its basis. A recovered type stands alone in this basis. An internal cut separates two adjacent source code points within a word in **every** fitting uniquely decodable code. When it is missing, the basis itself supplies a fit without that cut. No letter identity is being guessed. Each prefix uses its own observed alphabet. Samples overlap by construction, so the eight collection and size combinations are dependent.

In both tables, **length bins** count distinct basis entries of lengths 1, 2, 3–5, 6–10 and 11+ respectively, in source code points. **Uses** counts occurrences of nonsingleton basis entries. Exact counts by length are in the numeric aggregate.

### Given word breaks

| Collection | Words | Types recovered | Internal cuts | Basis size | Length bins | Uses |
|---|---:|---:|---:|---:|---|---:|
| Fontenay | 149 | 4/51 (7.8%) | 0/598 (0.0%) | 116 | 4 / 8 / 44 / 58 / 2 | 134 |
| Fontenay | 315 | 4/57 (7.0%) | 0/1364 (0.0%) | 236 | 4 / 10 / 85 / 127 / 10 | 292 |
| Fontenay | 502 | 14/63 (22.2%) | 154/2239 (6.9%) | 327 | 14 / 7 / 96 / 191 / 19 | 394 |
| Fontenay | 1154 | 22/67 (32.8%) | 1514/4912 (30.8%) | 502 | 22 / 20 / 144 / 295 / 21 | 723 |
| BnF24432 | 149 | 8/51 (15.7%) | 12/513 (2.3%) | 91 | 8 / 15 / 38 / 29 / 1 | 139 |
| BnF24432 | 315 | 10/58 (17.2%) | 85/1043 (8.1%) | 185 | 10 / 20 / 86 / 67 / 2 | 266 |
| BnF24432 | 502 | 13/63 (20.6%) | 215/1629 (13.2%) | 259 | 13 / 31 / 115 / 97 / 3 | 423 |
| BnF24432 | 1154 | 15/69 (21.7%) | 813/3578 (22.7%) | 431 | 15 / 45 / 195 / 168 / 8 | 968 |

### Removing only within-run spaces

This control retains each archived run's endpoints, including the supplied end of a token prefix. The final column counts forced divisions at erased spaces. None survived in any case. No discontinuity or change of run was joined.

| Collection | Words | Types recovered | Internal cuts | Basis size | Length bins | Uses | Runs | Erased cuts recovered |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| Fontenay | 149 | 0/51 (0.0%) | 0/598 (0.0%) | 33 | 0 / 2 / 4 / 6 / 21 | 33 | 33 | 0/116 |
| Fontenay | 315 | 0/57 (0.0%) | 0/1364 (0.0%) | 71 | 0 / 2 / 7 / 9 / 53 | 71 | 71 | 0/244 |
| Fontenay | 502 | 1/63 (1.6%) | 0/2239 (0.0%) | 112 | 1 / 2 / 8 / 16 / 85 | 112 | 113 | 0/389 |
| Fontenay | 1154 | 1/67 (1.5%) | 0/4912 (0.0%) | 251 | 1 / 2 / 17 / 39 / 192 | 251 | 252 | 0/902 |
| BnF24432 | 149 | 2/51 (3.9%) | 0/513 (0.0%) | 33 | 2 / 1 / 3 / 3 / 24 | 41 | 43 | 0/106 |
| BnF24432 | 315 | 2/58 (3.4%) | 0/1043 (0.0%) | 68 | 2 / 1 / 8 / 3 / 54 | 79 | 82 | 0/233 |
| BnF24432 | 502 | 2/63 (3.2%) | 0/1629 (0.0%) | 108 | 2 / 2 / 8 / 7 / 89 | 119 | 122 | 0/380 |
| BnF24432 | 1154 | 2/69 (2.9%) | 1/3578 (0.028%) | 259 | 2 / 5 / 14 / 20 / 218 | 270 | 274 | 0/880 |

## Checks and limits

All 16 source computations and their 16 matching nonprefix encodings passed independent certificate verification. Each planted ciphertext basis and segmentation was the exact image of its source counterpart. This verifies recovery of the coarser units, including when a unit combines several letters. The [aggregate audit](../tools/free_hull_fit_audit.py) checked the original internal opportunities across both layouts, run and seam arithmetic, length histograms, singleton counts, lost cuts and monotonicity. Total CPU 1.8438 seconds through the output check, 40,833,024 bytes peak working set. Summary SHA-256 `b9280d8899bf0f6895c31f92e6cea4d920a3c8abe13daa25085f66123b22d05d`.

