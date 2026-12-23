# E190 — Version2 exact replay after input-layout reconstruction correction

Originalv1 verifier FAIL is retained with originalscript, log,guard,194matchingrecords andfirstmismatch. Originalproductiondata/training/checkpoints/outputs and allnumeric tolerances remain unchanged.

Directdiagnosis verifies every savedarray equals productionarray byvalue, but old NumPy.copy() converts the inherited Fortran-order featurearrays to C-order; Torch inherits this layout. Directpairedmodule/functionalgradients agree through384updates whenusingthe sameinputs. Fixed48-updatecoarse state andFITvariable003 reproduce the original loss underpreserved K-order and the mismatchedloss underold C-order. This is directmemorylayout evidence, not a claim about everyGPUfailure.

Version2 changes only the verifier copy to order=K, preserving the original featurearray/tensor strides. Keep original31fixtures,202rasters,57,600bitexactupdates/16fullstates/808exactemissions/1,616graphchecks and1e-10graph tolerance. No training rerun, endpointselection, tolerance relaxation or historical/CALexposure. Newvalidation filenamev2 distinguishes qualification from originalfailedgate. If v2fails, preserve it and diagnose; no silent rescue.
