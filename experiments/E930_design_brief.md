_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E930 design brief — continuity can create a joining feature

Prepared after E929 and Checkpoint145; DRAFT, not registered or executed.

Question: does a fixed unary-plus-Potts-continuity objective preserve absence
of E912's local upper-bar/two-branch feature? This is a named physical-measurement
prerequisite motivated by E926's already-read continuity description, not a
generic extra key/grid experiment, full HBA replication or source-body rereading.

Owned3x3 latent mask, row-major bits (1=foreground):

    1 0 1
    1 0 1
    1 0 1

All correct pixel labels cost0. An incorrect label costs100 except the top-middle
background pixel, whose incorrect foreground label costs1. Energy is summed
unary cost plus c times the number of unordered four-neighbor label differences.
Use exactly c=0,1,2. All edges have this penalty: no edge-detector suppression.
These costs are stipulated artificial observations, not empirical likelihoods,
physical uncertainty probabilities or a Laplacian/Canny implementation.

Enumerate all512 label masks for each c, retaining every integer energy and ALL
minimizers in ascending row-major encoding. Use E912's original producer and
reference feature implementations unchanged, depth2/connectivity4 only. Predict
c0: energy0/unique original365/score0/two global foreground components;
c1: energy6/exact tied masks365,367/feature set0,1;
c2: energy11/unique bridge367/score1/one global foreground component.
Mask367 changes only top-middle to1. Original energies0,6,12; bridge1,6,11.
Verify actual all-mask energy tables, feature graphs, component partitions and
minimizer sets with independent implementations, plus an exact integer mincut
reference. Retain all ties and direct witnesses; no tie-breaking or parameter
search. A pass refutes only universal feature-absence preservation for this model.

Before actual enumeration: register predictions; qualify independent energy/
graph-cut equivalence, maxflow/mincut, feature and tie handling on owned fixtures,
known positives/negatives/invalid types and complete final-driver outputs,
including real failed/missing/deadline child controls. Freeze, local release
commit, terminal launch permit, exclusive paths. CPU standard library only,
No URL acquisition, source pixels, metadata/body rereads, native/protected data,
new model, download, language/key/translation inference or cloud requirement.
E912512-mask qualification previously evaluated these shapes for the feature;
that reuse is disclosed and supplies neither new independent data nor an
independent semantic reviewer. New evidence would concern the specified energy
and its exact optimum set. H012 on real writing remains untested.
