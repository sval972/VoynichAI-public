_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E364: qualify a bounded loop-topology measurement before source use

Register before qualification. E357 connected components and E359 horizontal runs cannot be assumed to be letters; E360/E361 shared strokes remain uncertain. Enclosed background holes may supply another neutral ink feature without requiring atomic letter boundaries. This qualification measures digital holes only; it does not classify glyphs, decode known words, prove physical loops or inspect any source image/corpus. No real historical or Voynich pixels in E364.

For foreground connectivity8, use complementary background4; foreground4 sensitivity uses background8. Add a one-pixel background frame to the binary mask. Every connected background component not touching that frame is a digital hole. Preserve exact original-coordinate pixels, area and bbox for all holes, including tiny ones; no area threshold or morphology. Use previously qualified E357 floodfill on padded background. Independent oracle uses direct unpadded row-run background components and discards every component touching original border. No production topology import in the oracle.

G1 ten scientific fixtures PASS: empty, solid, small ring, larger ring, two holes, diagonal escape complement, open ring, invalid mask/geometry, explicit padded-pixel cap, nonmutation. G2 every4×4binary mask under both foreground/complementary-background choices independently matches full hole partitions, areas and boxes (131072cases), not only counts. G3 preregistered diagonal escape gives one hole for foreground8/background4 and zero for foreground4/background8. All uncertainty of physical interpretation remains external to this digital qualification.

