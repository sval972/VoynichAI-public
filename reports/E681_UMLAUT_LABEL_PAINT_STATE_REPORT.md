# E681: the extra label bars are white, but nonpainting is not certified

## Plain-language explanation

**Question.** Do the extra bars in the PDF's umlaut labels represent visible
label text, or can the PDFitself prove they do not paint?

**Approach.** Trace the original PDFdrawing state for all label text, including
colors, opacity, rendering modes and clipping. Accept a nonpainting claim only
under fixed conservative rules. No new image view or German answer is used.

**Findings.** All three extra bars use white fill and ordinary painting mode.
The document does not embed their ordinary text font, so qualified glyph-outline
bounds cannot be obtained from this source. None of the three receives a
nonpainting certificate. All remain POSSIBLY_PAINTED_OR_UNQUALIFIED.

**Significance.** We now know a concrete source-format difference between the
extra bars and ordinary black labels. That is useful documentary evidence,
but white paint can cover other ink and is not the same as no painting. We
have not silently removed the bars or repaired a key to improve its score.

**Limitations.** This is a PDFprogram-state audit, not an independent pixel
reading. Missing embedded font data prevents a source-only outline certificate.
The reason the authors included these white bars is unknown. Existing exact
label gates and reader outcomes remain unchanged.

**Next step.** Close the no-paint-certificate route. A separately registered
black-text caption view could retain all excluded white operations explicitly
and test agreement with already frozen source-guided labels. It must not be
called proof that white glyphs are invisible, nor applied to Voynich images.

## Complete source observations

All411page7text-show operations and78operations associated with the label
column are retained. All35key rows and the header remain in scope. The three
singlefont20bars are source operation1187(row2,Ä),2388(row17,Ö),2867(row23,Ü).
Each uses text renderingmode0, fill grayscale1(white), and ordinary nonzero
opacity. There is no Tr3/7or zero-opacity certificate for these operators.

Their active enclosing clip rectangles are preserved with exact source-operator
references and page transforms. A text origin or approximate font-wide bounding
box outside a rectangle is not an adequate glyph-bound proof. Because the
ordinary TrueTypefont20has no embedded FontFile2, this experiment withholds all
glyph outline bounds instead of substituting a systemfont. No source font was
downloaded and no new font pixels were rendered.

White fill alone was deliberately not a registered nonpainting criterion.
The result is therefore three unresolved classifications, not three successful
invisibility proofs. Source-only color evidence may support a different,
explicit caption-channel question later. It does not alter the original raw
text, font20encoding, E676annotation, same-font/alias bridge or E680reader.

## Conservative method and correctness

The sidecar tracks q/Qgraphicsstate restoration, page/Formmatrix and enclosing
boundaries, font/scale/rise, text render mode, fill/strokecolors, opacity/blend/
softmask state and rectangle clipping. Unsupported path/glyphclip geometry
retains a safe prior enclosure and explicit uncertainty. A new clipping operation
can only narrow a known enclosure; unsupported geometry never justifies expansion
or a claim of invisibility. Sourcepaint and extractedtext remain distinct.

Nonpainting classifications require render mode3/7, zero opacity of every
active paint channel in qualified transparency state, or a source-qualified
filled-glyph bound outside the known enclosing clip. Outline bounds alone do
not cover stroke extent, so clipping certificates are withheld for stroked
text. No unsupported renderer/font state is promoted to a qualified bound.

Nineteen fixtures and2048seed681artificial state/bounds cases pass, including
white versus invisible paint, fill/stroke channels, zero/partial opacity,
q/Qrestoration, softmask uncertainty, unsupported paths, clipping, affine font
size/scale/rise and the difference between origin and outline. A focused stroke
fixture prevents claiming filled-outline bounds also enclose all stroked ink.

Independent audit imports neither producer state machine nor classifier. It
replays all2048cases and the original PDFcontent streams, compares every one
of411text states, raw operands, sourcefont/resource identities and label-cell
associations, and verifies all three whitebar observations. The shared external
pypdf parser is disclosed. Font-program absence and withheld bounds are checked
directly in the source descriptor. P1retention/P2conservativeclassifications/
P3noanswerfitting pass; nonpainting readiness for the three bars does not pass.

## Preservation and execution

The first source framer assumed FontFile2existed and stopped before tracing.
Its KeyError/guard and empty output directory are preserved. AdditiveV2records
the missing source font as UNKNOWNgeometry and continues only other registered
paint-state checks. No substitution, source/gate change or answer-based repair.

Code, qualification and source outputs were separately frozen before audit.
The short CPUstages have clean physical storage guards. No further image,
render, crop, native/protected exposure, source download, reader/key change,
training/LM/GPU/Azure, installation, contact/publication or reset occurred.
The no-paint route is CLOSEDwithout a font/clip/tolerance rescue.

[Protocol](../experiments/E681_UM_MLAUT_LABEL_PAINT_STATE_PROTOCOL.md),
all label-bar states,
complete page trace,
[independent audit](../results/E681/v1/independent_audit.json).
