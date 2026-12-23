# Why the Windows memory probe stopped

On the same 64-bit CPython 3.13.15 executable, Windows installation and machine used for the E2401 rehearsal, the untyped call to GetProcessMemoryInfo returned false. Reading the Windows error immediately gave **6, invalid handle**. Declaring GetCurrentProcess's return type and GetProcessMemoryInfo's parameter types as in the existing E282 probe gave a successful reading of 26,218,496 bytes peak working set. The untyped Python handle value was −1; the pointer-width value was 18,446,744,073,709,551,615. Both the 72-byte basic structure and the 80-byte extended structure failed with the untyped interface and succeeded with the typed interface. This reproduces a sufficient cause for exit 3 on the tested runtime. The original process saved its exit code only. Its immediate Windows error cannot be read retrospectively. [Original E282 typed probe](../tools/E282_process_memory.py) · Measured values

The actual launcher frozen for E2402 took a synchronous memory reading before creating its one-shot marker. Four separate synthetic child processes used that launcher under the producer interpreter.

| Harmless child | Exit | Start marker | Result | Distinguishing evidence |
|---|---:|---|---|---|
| Allocated 32 MiB and touched 8,192 pages | 0 | Yes | Yes | Workload checksum 8,192 |
| Injected failed first read | 3 | No | No | Error 6 before marker |
| Injected failed running read | 3 | Yes | No | Error 6 after start |
| Allocated 32 MiB under an eight-MiB headroom | 4 | Yes | No | Measured peak 55,087,104 bytes exceeded the synthetic cap |

The failure injections exercise the launcher's handling of an operating-system error. The separate untyped experiment above produced the real API error. Running faults have a durable phase and cause distinct from a measured cap exceedance. A final synchronous reading precedes result publication. The exercise used synthetic memory allocations only. E2401's marker and closed attempt were preserved. [Future launcher](../tools/monitored_study_pass.py) · [Executable rehearsal](../tools/monitor_rehearsal.py)
