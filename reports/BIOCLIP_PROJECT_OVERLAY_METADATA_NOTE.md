# Additional project-overlay dependency metadata

19 October 2026. Operational inventory, no model experiment.

## Plain-language explanation

The earlier inventory checked four direct environment sites. This checks each
immediate project environment plus its conventional Lib/site-packages and
site-packages locations, including overlays without pyvenv.cfg. It reads only
selected distribution metadata, preserving raw copies and hashes and checking
Name/Version with header regular expressions and standard metadata readers.
No target package is imported, no environment is changed and no model runs.

Unreadable entries are recorded as unknown; not-found applies only to accessible
selected entries. Permission restrictions are not bypassed. Distribution records
do not prove import order, ABI/CPU compatibility or resolved dependency markers.
Separate sites/versions remain separate. The next step is an explicit dependency
plan and separately registered CPU qualification; no native data is needed.

## Direct-site findings


### environments/E400_pyarrow20

No accessible selected records.
Unreadable selected entries: 0.

### environments/E560_pypdf610

No accessible selected records.
Unreadable selected entries: 0.

### environments/E582_z3_5_1_0

No accessible selected records.
Unreadable selected entries: 0.

### environments/E582_z3_5_1_0/site-packages

No accessible selected records.
Unreadable selected entries: 0.

### environments/kraken600_cpu_overlay

No accessible selected records.
Unreadable selected entries: 0.

### environments/kraken600_cpu_overlay/Lib/site-packages

- fsspec 2025.12.0
- numpy 2.0.2
- packaging 24.2
- protobuf 7.36.2
- pyyaml 6.0.3
- regex 2026.9.29
- requests 2.34.2
- torchvision 0.21.0+cu124
- tqdm 4.70.1
Unreadable selected entries: 0.

### environments/torch260_cu124

No accessible selected records.
Unreadable selected entries: 0.

### environments/torch260_cu124/Lib/site-packages

- filelock 3.32.3
- fsspec 2026.7.0
- torch 2.6.0+cu124
Unreadable selected entries: 0.
