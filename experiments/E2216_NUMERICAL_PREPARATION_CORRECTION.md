# E2216 log-domain preparation correction

## Exact technical issue and retained partial

Preparation2 added a length512 edge case with constant letter probabilities .005,.005 and EOS .99. The exact supported width probability is positive but its floating value underflows to zero. The original width_log_probability took log of that floating value and raised ValueError. This concerns the full supported computational range and required correction before native access.

The original full invented rehearsal1795105898354786100 was interrupted through its known execution session. It has no producer main or completed auditor. Its source, progress and completed group sidecars remain, with a host-interruption receipt and original code copies in results/E2216/preparation/underflow_repair1. No Python exception receipt was emitted by that host interrupt. All results remain incomplete, with no scientific verdict.

## Frozen correction and qualification

Compute log width probability directly as logA_L minus the logsumexp of all feasible log masses. Width sampling probabilities, RNG schedules, absorption recursions, spelling laws, cohorts, references, information, scientific endpoints, tolerances and caps stay exactly the same. The corrected extreme log probability is -2353.252015375775 in agreement with the independent forward calculation. Eighteen normalizations/1134 probabilities/70 comparisons/150 paired draws still pass.

Use one complete owned rerun with repaired bindings and small qualification. This consumes the one preparation technical recovery, with zero native source admissions. The initial bound amendment2400s remains. No additional preparation block, parameter retuning, new data or protected source is introduced. The second preparation block must deliver complete producer/auditor/independent results or park. Native entry points remain closed until complete qualification and registration.
