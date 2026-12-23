# E2428 | Detailed results

[Decision](../E2428_UNSPACED_ENDINGS_DECISION.md) · [Lock](../../experiments/E2428_LOCK.md). Rates are percentages. Differences are terminal minus interior in percentage points. Controls count comparisons before weighting. Each subgroup averages its eligible rows within each contributing sheet, then sheets equally.

## Known answers, calls per 20 with Wilson 95% intervals and single-sheet ordinary types (min / median / max)

| Mechanism | IT | ZL | Joint | IT S Δ | ZL S Δ | IT singleton shapes | ZL singleton shapes |
|---|---|---|---|---|---|---|---|
| cluster | 1 (0.9–23.6%) | 1 (0.9–23.6%) | 1 (0.9–23.6%) | -0.150 | -0.506 | 4 / 8 / 10 | 5 / 7.5 / 10 |
| flat | 1 (0.9–23.6%) | 1 (0.9–23.6%) | 0 (0.0–16.1%) | 0.467 | 0.741 | 7 / 9 / 10 | 7 / 8 / 9 |
| plant | 20 (83.9–100.0%) | 20 (83.9–100.0%) | 20 (83.9–100.0%) | 53.697 | 54.575 | 6 / 8 / 10 | 6 / 8 / 10 |

## Constructed word stream

| Panel | Rows | Admitted | Fraction % | Controls | D Δ | P Δ | S Δ | Wins rebuilt | Wins fixed | Changed scores / 199 |
|---|---|---|---|---|---|---|---|---|---|---|
| exchange | 890 | 183 | 20.562 | 204 | 0.000 | 0.000 | 0.000 | 0 | 0 | 0 |
| fixed | 864 | 82 | 9.491 | 93 | 0.893 | 0.893 | 0.000 | 0 | 0 | 0 |
| whole | 890 | 183 | 20.562 | 204 | 0.000 | 0.000 | 0.000 | 0 | 0 | 0 |

## IT absolute rates

| Class | Final | Interior | Difference |
|---|---|---|---|
| D | 16.087 | 9.755 | 6.332 |
| P | 16.087 | 9.755 | 6.332 |
| S | 11.593 | 7.567 | 4.026 |
| inside_token | 1.982 | 1.891 | 0.091 |
| internal_cut | 2.513 | 0.297 | 2.215 |
| optional | 0.000 | 0.000 | 0.000 |

## IT diagnostics (less excludes gathering 20 from both sides)

| Panel | Rows | Controls | Sheets | Gatherings | Strict | D Δ | P Δ | S Δ | Possible only Δ | Enclosed with cuts Δ | Inside token Δ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 545 | 746 | 43 | 15 | 545 | 6.332 | 6.332 | 4.026 | 0.000 | 2.215 | 0.091 |
| less | 326 | 436 | 37 | 14 | 326 | 12.602 | 12.602 | 6.866 | 0.000 | 2.948 | 2.788 |
| length | 1461 | 2761 | 45 | 16 | 1461 | 13.627 | 13.627 | 9.119 | 0.000 | 1.134 | 3.374 |
| both | 177 | 205 | 31 | 15 | 177 | 2.454 | 2.454 | 2.505 | 0.000 | 1.490 | -1.541 |
| strict | 545 | 746 | 43 | 15 | 545 | 6.332 | 6.332 | 4.026 | 0.000 | 2.215 | 0.091 |
| suffix | 1710 | 5193 | 44 | 15 | 1710 |  |  | 8.948 |  |  |  |
| suffix_less | 1045 | 3001 | 38 | 14 | 1045 |  |  | 8.861 |  |  |  |
| matched_offsets own | 225 | 298 | 38 | 15 | 225 | 3.310 | 3.310 | 4.420 | 0.000 | 0.478 | -1.587 |
| matched_offsets common | 225 | 298 | 38 | 15 | 225 | 4.915 | 4.915 | 2.573 | 0.000 | 3.172 | -0.830 |
| all_slots own | 179 | 244 | 36 | 15 | 179 | 1.734 | 1.734 | 2.096 | 0.000 | 1.364 | -1.726 |
| all_slots common | 179 | 244 | 36 | 15 | 179 | 6.308 | 6.308 | 1.357 | 0.000 | 4.512 | 0.439 |

The raw suffix comparison uses S only.

## IT structural breakdown

| Panel | Rows | Controls | Sheets | Gatherings | Strict | D Δ | P Δ | S Δ | Possible only Δ | Enclosed with cuts Δ | Inside token Δ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| class P0 | 541 | 741 | 43 | 15 | 541 | 6.431 | 6.431 | 4.106 | 0.000 | 2.228 | 0.097 |
| class P1 | 4 | 5 | 1 | 1 | 4 | -25.000 | -25.000 | -25.000 | 0.000 | 0.000 | 0.000 |
| controls 1 | 390 | 390 | 42 | 15 | 390 | 5.828 | 5.828 | 4.420 | 0.000 | 0.579 | 0.829 |
| controls 2 | 116 | 232 | 26 | 13 | 116 | 5.721 | 5.721 | 5.562 | 0.000 | 3.084 | -2.925 |
| controls 3 | 32 | 96 | 16 | 8 | 32 | 17.969 | 17.969 | 5.208 | 0.000 | 12.500 | 0.260 |
| controls 4 | 7 | 28 | 7 | 4 | 7 | 50.000 | 50.000 | 25.000 | 0.000 | 14.286 | 10.714 |
| follow unknown | 44 | 53 | 27 | 13 | 44 | 22.531 | 22.531 | 15.741 | 0.000 | 5.556 | 1.235 |
| follow verified | 501 | 693 | 42 | 15 | 501 | 2.764 | 2.764 | 1.260 | 0.000 | 1.776 | -0.271 |
| length 2 | 34 | 38 | 19 | 10 | 34 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| length 3 | 40 | 49 | 19 | 9 | 40 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| length 4 | 110 | 146 | 31 | 13 | 110 | 9.339 | 9.339 | 6.720 | 0.000 | -0.806 | 3.425 |
| length 5 | 179 | 255 | 34 | 15 | 179 | 7.185 | 7.185 | 3.669 | 0.000 | 5.016 | -1.500 |
| length 6 | 136 | 200 | 33 | 14 | 136 | 19.082 | 19.082 | 18.059 | 0.000 | 3.991 | -2.968 |
| length 7 | 41 | 52 | 20 | 9 | 41 | 6.667 | 6.667 | 0.500 | 0.000 | 2.667 | 3.500 |
| length 8 | 4 | 5 | 2 | 1 | 4 | 12.500 | 12.500 | 12.500 | 0.000 | 0.000 | 0.000 |
| length 9 | 1 | 1 | 1 | 1 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| split train | 343 | 486 | 32 | 15 | 343 | 7.928 | 7.928 | 6.121 | 0.000 | 0.851 | 0.956 |
| split validation | 202 | 260 | 22 | 12 | 202 | 1.950 | 1.950 | 0.586 | 0.000 | 3.654 | -2.290 |

## IT assessment omissions, original references

| Deleted | Rows | Sheets | S Δ |
|---|---|---|---|
| character d | 544 | 43 | 4.031 |
| character l | 485 | 42 | 3.887 |
| character m | 541 | 43 | 4.118 |
| character n | 473 | 41 | 9.731 |
| character o | 543 | 43 | 4.219 |
| character r | 509 | 42 | 3.219 |
| character s | 542 | 43 | 3.948 |
| character y | 178 | 36 | 3.477 |
| gathering q1 | 538 | 40 | 3.703 |
| gathering q13 | 405 | 38 | 4.291 |
| gathering q14 | 509 | 42 | 3.956 |
| gathering q15 | 536 | 41 | 3.734 |
| gathering q17 | 540 | 41 | 3.409 |
| gathering q19 | 528 | 41 | 3.866 |
| gathering q2 | 532 | 39 | 6.575 |
| gathering q20 | 326 | 37 | 3.671 |
| gathering q3 | 516 | 39 | 4.306 |
| gathering q4 | 525 | 39 | 3.047 |
| gathering q5 | 537 | 41 | 3.816 |
| gathering q6 | 532 | 40 | 3.685 |
| gathering q7 | 539 | 41 | 3.612 |
| gathering q8 | 525 | 41 | 3.837 |
| gathering q9 | 542 | 42 | 4.915 |
| sheet q1-1 | 544 | 42 | 4.121 |
| sheet q1-2 | 543 | 42 | 4.121 |
| sheet q1-4 | 541 | 42 | 3.526 |
| sheet q13-1 | 516 | 42 | 4.204 |
| sheet q13-2 | 521 | 42 | 3.873 |
| sheet q13-3 | 522 | 42 | 4.121 |
| sheet q13-4 | 530 | 42 | 4.121 |
| sheet q13-5 | 496 | 42 | 4.049 |
| sheet q14-1 | 509 | 42 | 3.956 |
| sheet q15-1 | 540 | 42 | 3.645 |
| sheet q15-2 | 541 | 42 | 4.121 |
| sheet q17-1 | 543 | 42 | 4.121 |
| sheet q17-2 | 542 | 42 | 3.328 |
| sheet q19-1 | 533 | 42 | 3.774 |
| sheet q19-2 | 540 | 42 | 4.121 |
| sheet q2-1 | 540 | 42 | 4.121 |
| sheet q2-2 | 544 | 42 | 6.502 |
| sheet q2-3 | 539 | 42 | 3.725 |
| sheet q2-4 | 544 | 42 | 4.121 |
| sheet q20-1 | 504 | 42 | 3.850 |
| sheet q20-2 | 523 | 42 | 4.013 |
| sheet q20-3 | 524 | 42 | 4.121 |
| sheet q20-4 | 503 | 42 | 3.951 |
| sheet q20-5 | 501 | 42 | 3.905 |
| sheet q20-6 | 496 | 42 | 4.000 |
| sheet q3-1 | 536 | 42 | 3.857 |
| sheet q3-2 | 544 | 42 | 4.121 |
| sheet q3-3 | 533 | 42 | 3.923 |
| sheet q3-4 | 538 | 42 | 4.462 |
| sheet q4-1 | 540 | 42 | 3.169 |
| sheet q4-2 | 538 | 42 | 3.781 |
| sheet q4-3 | 541 | 42 | 4.121 |
| sheet q4-4 | 541 | 42 | 4.121 |
| sheet q5-2 | 539 | 42 | 3.725 |
| sheet q5-4 | 543 | 42 | 4.121 |
| sheet q6-2 | 544 | 42 | 4.121 |
| sheet q6-3 | 540 | 42 | 3.169 |
| sheet q6-4 | 538 | 42 | 4.462 |
| sheet q7-1 | 541 | 42 | 3.526 |
| sheet q7-3 | 543 | 42 | 4.121 |
| sheet q8-1 | 544 | 42 | 4.121 |
| sheet q8-2 | 526 | 42 | 3.746 |
| sheet q9-1 | 542 | 42 | 4.915 |

## IT donor matches, summed per slot including reuse

| Role | Slots | D | P | Enclosed | S | Start only | End only | Whole line only | Internal only | Mixed | Absent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| body | 746 | 69455 | 69455 | 69708 | 227225 | 1 | 1 | 0 | 69 | 642 | 33 |
| end | 545 | 35776 | 35776 | 36023 | 145248 | 0 | 11 | 0 | 40 | 432 | 62 |

## ZL absolute rates

| Class | Final | Interior | Difference |
|---|---|---|---|
| D | 16.376 | 13.240 | 3.136 |
| P | 14.493 | 12.324 | 2.169 |
| S | 11.386 | 9.054 | 2.331 |
| inside_token | 1.764 | 2.177 | -0.413 |
| internal_cut | 1.343 | 1.093 | 0.251 |
| optional | 1.883 | 0.916 | 0.967 |

## ZL diagnostics (less excludes gathering 20 from both sides)

| Panel | Rows | Controls | Sheets | Gatherings | Strict | D Δ | P Δ | S Δ | Possible only Δ | Enclosed with cuts Δ | Inside token Δ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 352 | 476 | 39 | 15 | 242 | 3.136 | 2.169 | 2.331 | 0.967 | 0.251 | -0.413 |
| less | 208 | 282 | 33 | 14 | 150 | 4.949 | 2.574 | 0.747 | 2.375 | -0.095 | 1.922 |
| length | 909 | 1649 | 45 | 16 | 593 | 11.408 | 10.403 | 8.101 | 1.005 | 1.306 | 0.995 |
| both | 116 | 130 | 27 | 14 | 78 | 1.111 | 0.556 | 0.247 | 0.556 | 0.000 | 0.309 |
| strict | 242 | 332 | 39 | 15 | 242 | 8.383 | 8.383 | 4.583 | 0.000 | 1.096 | 2.704 |
| suffix | 1338 | 4064 | 44 | 15 | 736 |  |  | 6.036 |  |  |  |
| suffix_less | 803 | 2330 | 38 | 14 | 458 |  |  | 5.178 |  |  |  |
| matched_offsets own | 225 | 298 | 38 | 15 | 166 | 2.285 | 1.063 | 2.391 | 1.222 | 0.018 | -1.347 |
| matched_offsets common | 225 | 298 | 38 | 15 | 166 | 6.993 | 1.748 | 2.573 | 5.245 | 0.164 | -0.990 |
| all_slots own | 179 | 244 | 36 | 15 | 152 | 1.209 | -0.800 | 0.118 | 2.010 | 0.649 | -1.568 |
| all_slots common | 179 | 244 | 36 | 15 | 152 | 7.620 | 2.815 | 1.357 | 4.805 | 1.178 | 0.279 |

The raw suffix comparison uses S only.

## ZL structural breakdown

| Panel | Rows | Controls | Sheets | Gatherings | Strict | D Δ | P Δ | S Δ | Possible only Δ | Enclosed with cuts Δ | Inside token Δ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| class P0 | 349 | 472 | 39 | 15 | 239 | 3.350 | 2.383 | 2.417 | 0.967 | 0.251 | -0.285 |
| class P1 | 3 | 4 | 1 | 1 | 3 | -33.333 | -33.333 | 0.000 | 0.000 | 0.000 | -33.333 |
| controls 1 | 255 | 255 | 38 | 15 | 172 | 2.766 | 1.459 | 1.333 | 1.308 | 0.702 | -0.576 |
| controls 2 | 75 | 150 | 19 | 10 | 54 | 8.365 | 7.985 | 12.220 | 0.380 | -2.105 | -2.130 |
| controls 3 | 17 | 51 | 11 | 6 | 12 | 23.232 | 17.172 | 12.626 | 6.061 | 3.030 | 1.515 |
| controls 4 | 5 | 20 | 5 | 3 | 4 | 35.000 | 35.000 | 15.000 | 0.000 | 0.000 | 20.000 |
| follow unknown | 96 | 132 | 35 | 15 | 72 | 12.825 | 12.492 | 8.667 | 0.333 | 1.905 | 1.921 |
| follow verified | 256 | 344 | 35 | 15 | 170 | -2.041 | -2.935 | -0.225 | 0.894 | -1.720 | -0.991 |
| length 2 | 9 | 10 | 5 | 4 | 6 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| length 3 | 25 | 29 | 16 | 8 | 18 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| length 4 | 67 | 86 | 27 | 11 | 50 | 0.484 | -0.494 | 3.210 | 0.977 | -1.852 | -1.852 |
| length 5 | 115 | 157 | 30 | 12 | 79 | 0.922 | 0.644 | 0.698 | 0.278 | 1.890 | -1.944 |
| length 6 | 105 | 156 | 30 | 13 | 68 | 20.210 | 16.071 | 16.161 | 4.139 | -0.880 | 0.790 |
| length 7 | 28 | 34 | 16 | 10 | 20 | 7.292 | 5.208 | -5.208 | 2.083 | 6.250 | 4.167 |
| length 8 | 3 | 4 | 2 | 1 | 1 | 12.500 | 12.500 | 12.500 | 0.000 | 0.000 | 0.000 |
| split train | 224 | 310 | 30 | 15 | 150 | 7.531 | 7.059 | 6.520 | 0.473 | 0.174 | 0.365 |
| split validation | 128 | 166 | 19 | 10 | 92 | -2.568 | -4.629 | -3.140 | 2.060 | 0.789 | -2.278 |

## ZL assessment omissions, original references

| Deleted | Rows | Sheets | S Δ |
|---|---|---|---|
| character d | 351 | 39 | 2.326 |
| character l | 321 | 39 | 2.783 |
| character m | 348 | 39 | 2.376 |
| character n | 299 | 35 | 8.225 |
| character r | 328 | 38 | 2.901 |
| character s | 350 | 39 | 2.989 |
| character y | 115 | 34 | -3.228 |
| gathering q1 | 349 | 36 | 2.526 |
| gathering q13 | 267 | 34 | 2.032 |
| gathering q14 | 325 | 38 | 1.905 |
| gathering q15 | 346 | 37 | 2.457 |
| gathering q17 | 348 | 37 | 1.106 |
| gathering q19 | 342 | 37 | 1.267 |
| gathering q2 | 345 | 36 | 4.609 |
| gathering q20 | 208 | 33 | 1.447 |
| gathering q3 | 332 | 36 | 3.081 |
| gathering q4 | 336 | 35 | 2.360 |
| gathering q5 | 347 | 37 | 2.457 |
| gathering q6 | 345 | 36 | 2.526 |
| gathering q7 | 350 | 38 | 1.077 |
| gathering q8 | 338 | 38 | 2.393 |
| gathering q9 | 350 | 38 | 3.709 |
| sheet q1-1 | 351 | 38 | 2.393 |
| sheet q1-2 | 351 | 38 | 2.393 |
| sheet q1-4 | 351 | 38 | 2.393 |
| sheet q13-1 | 334 | 38 | 1.954 |
| sheet q13-2 | 336 | 38 | 2.393 |
| sheet q13-3 | 339 | 38 | 2.393 |
| sheet q13-4 | 343 | 38 | 2.393 |
| sheet q13-5 | 323 | 38 | 2.257 |
| sheet q14-1 | 325 | 38 | 1.905 |
| sheet q15-1 | 348 | 38 | 2.393 |
| sheet q15-2 | 350 | 38 | 2.393 |
| sheet q17-1 | 350 | 38 | 2.393 |
| sheet q17-2 | 350 | 38 | 1.077 |
| sheet q19-1 | 345 | 38 | 2.111 |
| sheet q19-2 | 349 | 38 | 1.516 |
| sheet q2-1 | 350 | 38 | 2.393 |
| sheet q2-2 | 351 | 38 | 5.024 |
| sheet q2-3 | 348 | 38 | 1.735 |
| sheet q20-1 | 325 | 38 | 2.328 |
| sheet q20-2 | 341 | 38 | 1.675 |
| sheet q20-3 | 336 | 38 | 2.475 |
| sheet q20-4 | 322 | 38 | 2.305 |
| sheet q20-5 | 321 | 38 | 2.181 |
| sheet q20-6 | 323 | 38 | 2.257 |
| sheet q3-1 | 345 | 38 | 2.393 |
| sheet q3-3 | 344 | 38 | 2.393 |
| sheet q3-4 | 347 | 38 | 2.919 |
| sheet q4-1 | 348 | 38 | 1.735 |
| sheet q4-2 | 346 | 38 | 1.954 |
| sheet q4-3 | 349 | 38 | 2.393 |
| sheet q4-4 | 349 | 38 | 3.270 |
| sheet q5-2 | 349 | 38 | 2.393 |
| sheet q5-4 | 350 | 38 | 2.393 |
| sheet q6-2 | 351 | 38 | 2.393 |
| sheet q6-3 | 350 | 38 | 2.393 |
| sheet q6-4 | 348 | 38 | 2.393 |
| sheet q7-1 | 350 | 38 | 1.077 |
| sheet q8-2 | 338 | 38 | 2.393 |
| sheet q9-1 | 350 | 38 | 3.709 |

## ZL donor matches, summed per slot including reuse

| Role | Slots | D | P | Enclosed | S | Start only | End only | Whole line only | Internal only | Mixed | Absent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| body | 476 | 31481 | 35223 | 35349 | 85191 | 1 | 1 | 0 | 52 | 399 | 23 |
| end | 352 | 15472 | 17627 | 17758 | 48499 | 1 | 4 | 0 | 36 | 272 | 39 |
