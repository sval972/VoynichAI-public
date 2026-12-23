# Local software metadata for a possible BioCLIP control

19 October 2026. Operational inventory, not a model-performance experiment.

## Plain-language explanation

Before planning a download or environment, we checked which relevant software
and hardware metadata already exists locally. The inventory read selected
installed-package metadata and queried GPU name, memory and driver. It did not
import model packages, install anything, load weights, contact a network source
or open manuscript images.

The project has a `torch260_cu124` environment reporting PyTorch 2.6.0+cu124 and
a separate `kraken600_cpu_overlay` reporting torchvision 0.21.0+cu124. Their
metadata alone does not prove the environments can be combined or used by
OpenCLIP. The NVIDIA query reports a GTX 1070, 8,192 MiB and driver 582.78.
CUDA compatibility, inference memory and numerical behavior remain untested;
local CPU qualification must come first. This gives no concrete Azure need.

No OpenCLIP distribution was found in the selected package sites. This is a
bounded inventory, not a global absence claim. Existing environments remain
unchanged. Any new environment/overlay, cache, download or model artifact must
stay inside the project and preserve these environments. A future reproducible
runtime design needs pinned packages, exact preprocessing and source-free CPU
checks before known historical controls, with no native or reserved data.

The evidence is `results/operations/bioclip_software_inventory_20261019/` plus
the clean `OP_bioclip_software_inventory_v1` storage guard. Executable, selected
METADATA and pyvenv configuration hashes were recorded. Only metadata was read;
these fingerprints do not inventory the complete runtime or prove capability.
No new scientific scope or native language, plant, meaning or translation claim.
