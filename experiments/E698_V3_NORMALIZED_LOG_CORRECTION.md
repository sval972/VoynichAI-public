_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E698 V3 — Preserve V2; fix long-log accumulation without changing tolerance

V2 exact masses/maxima/ties/cuts pass all1024cases/32143renderings. Its4096-letter
uniform log check differs from the independent formula by2.91948e-10, exceeding
the registered1e-10. The original runner incorrectly used1e-8 on this stress
all files/outputs, record this limitation and correct the assertion in V3.

V3 inherits unchanged V2 exact probability/witness code. Only log forward mass
changes: normalize the two log-state weights after each observed letter, retain
normalizing increments, then sum them and the final EOS log mass with math.fsum.
This is algebraically the same probability sum, with smaller intermediate logs.
No model/data/pseudocount/observation/tolerance change. Add strict4096 regression,
freeze V3 and rerun all1024originalcases/stresses. Independent audit must check
the original1e-10 threshold on every log comparison, including stress.
