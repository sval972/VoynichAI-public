_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can thick and thin applications of ink account for the f1r light/dark observation?

**The same labelled ink has a wide range of visible reflectance on parchment. Four external recipe controls changed from three correct class calls in their darker regions to one in their lighter regions.** Brightness alone cannot decide between different material and different deposition or coverage. This comparison leaves the spatial observation of apparent retracing on f1r open.

## What the two acquisitions measure

Stolfi described the ending of the first word of f1r line 2 and parts of the next word as darker over a paler outline in color photographs. This is a specific layering hypothesis. A darker line against lighter parchment, a heavier application of the same ink, edge mixing and an actual later stroke are physically different possibilities. A second pass can use the same recipe. The 2004 page is a source of locations and the hypothesis; no native picture or focal stroke was examined here. Other incidental literature search previews are outside the enrollment and earn no future held credit. [Stolfi, opening f1r example](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/04-07-15-retouching/)

| Measurement | Established comparability and limit |
|---|---|
| Visible and near-infrared reflectance | HYPERDOC used stabilized halogen illumination, dark reference subtraction, white-reference flat fielding and known reference reflectance. Its 400–1000 nm VNIR values are available on a 5 nm grid (about 0.15 mm/pixel). Its 900–1700 nm SWIR camera used a different spatial sampling (about 0.227 mm/pixel). The Yale filenames list nominal narrow illumination labels from 450 through 940 nm. Corresponding wavelengths in VNIR are plausible external approximations. A label alone gives no measured illumination spectrum, detector/filter response integral, linearization or calibrated target reflectance. |
| Ultraviolet and pseudo-color | UV excitation can produce emitted photons in longer-wavelength detection bands. Even reflected UV admitted through a UV-pass filter would be below the lower limit of the external 400 nm reflectance data for a nominal 365 nm source. A 450 nm reflectance value cannot stand in for blue light emitted under UV. The release documentation describes exposure correction using a Spectralon reference and 3 × 3 median filtering before pseudo-color display. It does not give an excitation/emission calibration on a common physical standard for these two datasets. |
| Spatial separation | E557–560 located 38 raw and four processed f1r entries and checked one raw header (8176 × 6132, one 16-bit sample). E564–566 established a local context location at **mark 1603**. There were 15 optical-to-Yale checks nearby, with 95th percentile residual 2.223 original Yale pixels. Two other contexts failed their support gates. E567's one observer saw no clear connector; E568 admitted the 365-labelled context and refused the 940-labelled geometry. None measures the local registration, optical point-spread width or stroke separation for Stolfi's line-2 outlines. A global registration or display size cannot supply that precision. |

[2014 release instructions and imaging credit, E560](E560_OPTICAL_INSTRUCTIONS_AND_BOUNDED_HEADERS_REPORT.md) · [Candidate filenames](E558_F1R_OPTICAL_FILE_METADATA_REPORT.md) · [Exposure metadata](E561_RAW_OPTICAL_TECHNICAL_TEXT_METADATA_REPORT.md) · [Local precision](E566_THREE_MARK_LOCAL_GEOMETRIC_SUPPORT_REPORT.md) · [Two additional labels](E568_TWO_ADDITIONAL_RAW_LABELS_REPORT.md) · [López-Baldomero et al., acquisition methods and Tables 1–3](https://doi.org/10.1038/s41597-025-05599-0)

## External measurement

The CC BY 4.0 Figshare v1 roster has 36 unaged VNIR ink minicubes on goatskin parchment, IDs 109–144, in three registered parent cubes (16, 9 and 11). The samples contain a square, brush writing and pen writing. Eight cubes were selected by recipe metadata before reading their values. This includes a same-parent control for adding water to the same sepia stock and held examples of three broad classes. Parent images supply disjoint captures. No hide identifiers, repeated independent manufacture of each exact recipe, quantitative ink-layer thickness at the pixels or equal mass per stroke were established. Training and holding out different pixels of one paint patch would overstate the independent support. [Original dataset and roster](https://doi.org/10.6084/m9.figshare.28319165.v1) · [Selection before reading](../literature/notes/HYPERDOC_EXTERNAL_CONTROL_20261202.md)

| Same-parent physical preparations | 450 nm | 535 nm | 625 nm | 940 nm |
|---|---:|---:|---:|---:|
| 109, undiluted sepia preparation in binder | .119 | .142 | .159 | .304 |
| 110, same stock with added water | .100 | .122 | .139 | .273 |

These are medians across all labelled ink pixels. The water-added preparation was darker at all four bands in this aggregate. The area covered by the ink, instrument and distribution of deposited material can differ. This single pair supplies no monotone conversion from brightness to dilution.

The second comparison took reference profiles from darker ink pixels of pure sepia, lampblack and standard iron-gall preparations on parent 42. For each held sample, the darkest and lightest quarters were defined by calibrated 535 nm reflectance. These groups measure apparent optical density only. The rule used Euclidean distance across three parchment-normalized contrasts at 450, 625 and 940 nm, each divided by its 535 nm contrast. Alignment of every material mask was checked against the original HDF5 class counts and published band means. The HDF5 member checksums and raw masks are retained. The compressed selective transfer was 193 MB. The first size guard compared the 403 MB expanded size with the download budget and stopped before any cube transfer. Lossless local storage and a check on the actual compressed transfer permitted all eight selected cubes without changing the science.

| Held sample, parent | Measured class | Dark region call | Light region call |
|---|---|---|---|
| 125, 43 | Carbon | Carbon | Sepia |
| 127, 43 | Metallo-gallate | Metallo-gallate | Metallo-gallate |
| 131, 43 | Sepia | Sepia | Metallo-gallate |
| 141, 44 | Sepia | Metallo-gallate | Metallo-gallate |

All eight region decisions are reported, with zero ties. They come from four samples on two parent captures. The median at 535 nm for the dark/light quarters of the same standard iron gall (124) was .098/.352. This gives a concrete same-material rival to a diagnosis from brightness. Two held preparations changed their inferred class solely with the lightness region selected. The test uses modern naturally varying strokes and squares; it gives no outcome for photographed manuscript ink or for the order of strokes. [Code](../tools/hyperdoc_parchment_control.py) · All values, predictions, denominators and member checksums

