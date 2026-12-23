_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E880 — Observe blocked requests without allowing them

19 October2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; BOUNDED_BLOCKED_PROCESS_DIAGNOSIS_COMPLETE.

## Plain-language explanation

**Question.** What was the fixed software asking to run when our audit blocked
a process, and can that be observed without letting it run?

**Approach.** We repeated the same limited synthetic software operations under a
NEW registered diagnostic contract. The old fixed inventory plus E879's separate
52current paths defined admitted selected files. Before blocking a process, the
collector saved safe bounded executable/arguments/current stage and live calling
frame names/file names/line numbers. No source lines, locals or environment
values were read. A separate checker verified links/ordering/schema and current
reported-file/probe evidence, without repeating target imports.

**Finding.** The bounded diagnosis completed and the separately checked selected-file/probe requirements passed. Prediction:True. New process requests observed:
3; all remain DENIED. Exact observations in the human projection:
```json
[
  {
    "index": 0,
    "event": "subprocess.Popen",
    "declared_stage": "IMPORT:torch",
    "command": {
      "status": "COMPLETE",
      "executable": {
        "kind": "str",
      },
      "argv": {
        "kind": "str",
      },
      "cwd": {
        "kind": "None"
      },
      "content_units": 63,
      "environment_values_omitted": true
    },
    "human_nearest8_frames": [
      {
        "module": "tools.E880_policy",
        "function": "audit",
        "line": 14
      },
      {
        "module": "subprocess",
        "function": "_execute_child",
        "line": 1534
      },
      {
        "module": "subprocess",
        "function": "__init__",
        "line": 1026
      },
      {
        "module": "subprocess",
        "function": "run",
        "line": 548
      },
      {
        "module": "subprocess",
        "function": "check_output",
        "line": 466
      },
      {
        "module": "platform",
        "function": "_syscmd_ver",
        "line": 283
      },
      {
        "module": "platform",
        "function": "_win32_ver",
        "line": 414
      },
      {
        "module": "platform",
        "function": "win32_ver",
        "line": 450
      }
    ],
    "retained_prefix_frames": 21,
    "retained_beyond8_human_UNREVIEWED": 13,
    "prefix_truncated": false
  },
  {
    "index": 1,
    "event": "subprocess.Popen",
    "declared_stage": "IMPORT:torch",
    "command": {
      "status": "COMPLETE",
      "executable": {
        "kind": "str",
      },
      "argv": {
        "kind": "str",
      },
      "cwd": {
        "kind": "None"
      },
      "content_units": 74,
      "environment_values_omitted": true
    },
    "human_nearest8_frames": [
      {
        "module": "tools.E880_policy",
        "function": "audit",
        "line": 14
      },
      {
        "module": "subprocess",
        "function": "_execute_child",
        "line": 1534
      },
      {
        "module": "subprocess",
        "function": "__init__",
        "line": 1026
      },
      {
        "module": "subprocess",
        "function": "run",
        "line": 548
      },
      {
        "module": "subprocess",
        "function": "check_output",
        "line": 466
      },
      {
        "module": "platform",
        "function": "_syscmd_ver",
        "line": 283
      },
      {
        "module": "platform",
        "function": "_win32_ver",
        "line": 414
      },
      {
        "module": "platform",
        "function": "win32_ver",
        "line": 450
      }
    ],
    "retained_prefix_frames": 21,
    "retained_beyond8_human_UNREVIEWED": 13,
    "prefix_truncated": false
  },
  {
    "index": 2,
    "event": "subprocess.Popen",
    "declared_stage": "IMPORT:torch",
    "command": {
      "status": "COMPLETE",
      "executable": {
        "kind": "str",
      },
      "argv": {
        "kind": "str",
      },
      "cwd": {
        "kind": "None"
      },
      "content_units": 70,
      "environment_values_omitted": true
    },
    "human_nearest8_frames": [
      {
        "module": "tools.E880_policy",
        "function": "audit",
        "line": 14
      },
      {
        "module": "subprocess",
        "function": "_execute_child",
        "line": 1534
      },
      {
        "module": "subprocess",
        "function": "__init__",
        "line": 1026
      },
      {
        "module": "subprocess",
        "function": "run",
        "line": 548
      },
      {
        "module": "subprocess",
        "function": "check_output",
        "line": 466
      },
      {
        "module": "platform",
        "function": "_syscmd_ver",
        "line": 283
      },
      {
        "module": "platform",
        "function": "_win32_ver",
        "line": 414
      },
      {
        "module": "platform",
        "function": "win32_ver",
        "line": 450
      }
    ],
    "retained_prefix_frames": 21,
    "retained_beyond8_human_UNREVIEWED": 13,
    "prefix_truncated": false
  }
]
```
Scope gates: {"at_least_one_safe_request_with_callframes": true, "no_observation_overflow": true, "only_process_denials": true, "process_observation_schema": true, "reference_reported_files_and_probes": true, "unchanged_runtime_checks_except_process_denial": true}.
Original zero-denial gate: False.
Full runtime readiness: False. Primary rows
11/11;metadata31/31; actual
ASCII tokenizer True;actualF32serializationTrue.

**Limitations.** Diagnosis success is NOT a runtime pass. The old zero-denial
criterion remains failed while these denials occur. This is only the new run;
E877's unrecorded commands/call sites remain UNKNOWN and its NOT_READY result
unchanged. Calling frames are runtime observations, not complete source review,
external causal proof or historical attribution. Only nearest8frames/event were
human-reviewed, though all retained prefixes up to32 were computationally checked.
Truncation/redaction/unsupported values remain explicit. Redaction is a bounded
heuristic, not a guarantee about every possible secret. Python audit is not full
nativeFD/child/OS/DLL security attestation. The reference shares OS/hash/runtime
primitives and the producer's module enumeration. Supplemental current bytes are
not historical identities, package ownership/version or publisher assurance.
No model recognition, manuscript key, meaning or translation was tested.

**Next step.** Choose a new narrowly registered question from the observed request/call-frame evidence. Any source-code review or prospective compatibility intervention needs a separate fixed protocol; keep all old denials/gates, never infer the old E877 commands or allow unknown processes, and defer weights/model/control images/native use.

## Correctness and preservation

Protocol experiments/E880_INSTRUMENTED_BLOCKED_PROCESS_RUNTIME_DIAGNOSIS_PROTOCOL.md;
original final results/E880/v1/independent_audit.json; exposure
data/metadata/E880_exposure_log.json. No child process permission was added.
Actual harmless Popen/system qualification calls were denied before execution;
the Popen marker remained absent. Fresh counts{"byte_redaction_addendum": 6, "controls": 9, "observe": 34, "stages": 24},
5owned controls/5staged failure cases. Old E877algorithm56/release16/nullchanged38
and E865reader5-process3-gate10 reused, NOT fresh replay. NonASCII-byte redaction
refinement beforefreeze has a separate six-case addendum/current positive owned
pair; original qualification remains unchanged. Cache fixture exact .pyc.bin
archived beforefreeze; generatedbytecode local/untracked/no forceadd.

Freeze1065bindings/32selected runtime
fingerprints; final1086bindings; selected module rows
2250/2200distinctpaths.
Driver47.567264s/guard50.094872s. One17007ASCII
derivedsummaryCOMPLETE/exclusiveintent/strictpairedreturn; allownedchildrenended.
180closed scopes/14originalP0partials unchanged. E877v3/addenda/E875missingprobe/
E870-E872-E855missingoriginals/E873unregistered/E867capstop/E861differences/E847
reservedpublicflags/holdouts/allclosed scopes/rawcopies/checksums/uncertainty/
witnesses/splitlogs/LFS/Gitmap preserved. No weights/model/sourceimages/native
body/features/statistics/training/holdout use, push/publication/contact/cloud/reset.
