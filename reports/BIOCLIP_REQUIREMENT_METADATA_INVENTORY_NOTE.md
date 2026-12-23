_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Selected local dependency metadata for the proposed OpenCLIP control

19October2026. Operational inventory, no model experiment.

## Plain-language explanation

The package metadata names dependencies without freezing most versions. We
checked selected existing Python environments for those distribution records,
so later runtime work can reuse verified local material instead of installing
an unspecified latest dependency set. No target package was imported, no model
ran and no environment was changed. We preserved every selected raw METADATA
file as a project-local copy and checked its Name/Version header independently
against the standard-library metadata reader.

These are installed-distribution claims, not proven import compatibility.
Direct environment sites are listed separately; inherited system sites and
import order have not been resolved. “Not found” applies only to each selected
site, not the entire machine. Requirement-name extraction does not resolve
version specifiers, extras or platform markers; training-only strings are not
silently installed as inference requirements. Header parsing may unfold fields;
the preserved raw bytes/checksums remain authoritative.

The next step is exact wheel-byte verification and bounded source inspection,
then a separately frozen local runtime using an explicit dependency plan and
source-free CPU correctness checks. No native data or cloud resources are needed.

## Selected direct-site records



- numpy 2.3.2
- packaging 25.0
- pillow 11.3.0
- pyyaml 6.0.3
- typing-extensions 4.15.0


- numpy 2.3.5
- packaging 26.3
- pandas 3.0.1
- pillow 12.3.0
- typing-extensions 4.16.0


- fsspec 2025.12.0
- numpy 2.0.2
- packaging 24.2
- protobuf 7.36.2
- pyyaml 6.0.3
- regex 2026.9.29
- requests 2.34.2
- torchvision 0.21.0+cu124
- tqdm 4.70.1


- filelock 3.32.3
- fsspec 2026.7.0
- torch 2.6.0+cu124
