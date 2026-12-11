# Threshold Tables

Written by `python3 thresholds.py`. Every figure in `THRESHOLDS.md` comes from `thresholds.json`, which holds the same numbers.

## Reach Quantile Sweep

| quantile | tau | inside | outside | reachable | beyond | unsampled | rows changing zone | branch rank correlation | growth top 20 kept | edge top 20 kept |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.010 | 0.662 | 6,573 | 335 | 4,013 | 335 | 0 | 1,033 | 0.805 | 1 | 0 |
| 0.020 | 0.689 | 6,382 | 526 | 3,822 | 526 | 0 | 842 | 0.805 | 3 | 0 |
| 0.050 | 0.732 | 6,115 | 793 | 3,555 | 793 | 0 | 575 | 0.927 | 10 | 0 |
| 0.075 | 0.774 | 5,791 | 1,117 | 3,231 | 1,117 | 0 | 251 | 0.982 | 11 | 0 |
| 0.100 | 0.791 | 5,540 | 1,368 | 2,980 | 1,368 | 0 | 0 | 1.000 | 20 | 20 |
| 0.125 | 0.804 | 5,250 | 1,658 | 2,690 | 1,658 | 0 | 290 | 1.000 | 8 | 0 |
| 0.150 | 0.815 | 4,954 | 1,954 | 2,394 | 1,954 | 0 | 586 | 1.000 | 4 | 0 |
| 0.200 | 0.826 | 4,574 | 2,334 | 2,014 | 2,334 | 0 | 966 | 1.000 | 2 | 0 |
| 0.250 | 0.835 | 4,275 | 2,633 | 1,715 | 2,633 | 0 | 1,265 | 1.000 | 1 | 0 |
| 0.300 | 0.844 | 3,947 | 2,961 | 1,387 | 2,961 | 0 | 1,593 | 0.894 | 2 | 0 |
| 0.400 | 0.859 | 3,467 | 3,441 | 907 | 3,441 | 0 | 2,073 | 0.894 | 0 | 0 |
| 0.500 | 0.873 | 3,119 | 3,789 | 559 | 3,789 | 0 | 2,421 | 0.867 | 1 | 0 |

## Minimum Solved Per Branch Sweep

| minimum | tau | inside | outside | reachable | beyond | unsampled | rows changing zone | branch rank correlation | growth top 20 kept | edge top 20 kept | unsampled branches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.791 | 5,540 | 1,368 | 2,980 | 1,368 | 0 | 0 | 1.000 | 20 | 20 | none |
| 5 | 0.791 | 5,540 | 1,368 | 2,980 | 1,368 | 0 | 0 | 1.000 | 20 | 20 | none |
| 10 | 0.791 | 5,540 | 1,368 | 2,980 | 1,368 | 0 | 0 | 1.000 | 20 | 20 | none |
| 11 | 0.791 | 5,540 | 1,368 | 2,980 | 1,239 | 129 | 129 | 1.000 | 13 | 20 | mind |
| 15 | 0.791 | 5,540 | 1,368 | 2,980 | 1,239 | 129 | 129 | 1.000 | 13 | 20 | mind |
| 20 | 0.791 | 5,540 | 1,368 | 2,980 | 1,239 | 129 | 129 | 1.000 | 13 | 20 | mind |
| 25 | 0.791 | 5,538 | 1,370 | 2,978 | 1,159 | 211 | 211 | 1.000 | 12 | 20 | chemistry, mind |
| 30 | 0.791 | 5,538 | 1,370 | 2,978 | 1,048 | 322 | 322 | 1.000 | 6 | 20 | chemistry, cosmology, mind |
| 35 | 0.791 | 5,535 | 1,373 | 2,975 | 815 | 558 | 558 | 1.000 | 6 | 19 | applied, biophysics, chemistry, cosmology, mind |
| 45 | 0.791 | 5,516 | 1,392 | 2,956 | 740 | 652 | 652 | n/a | 3 | 19 | applied, biophysics, chemistry, cosmology, information, mind |
| 60 | 0.791 | 5,516 | 1,392 | 2,956 | 740 | 652 | 652 | n/a | 3 | 19 | applied, biophysics, chemistry, cosmology, information, mind |
| 100 | 0.791 | 5,491 | 1,417 | 2,931 | 541 | 876 | 876 | n/a | 3 | 18 | applied, biophysics, chemistry, cosmology, information, mind, physics |

## Ring Radius Sweep

| core | outer | rank correlation of radius with 1 - reach | inverted pair share | disc area inside frontier | disc area in core | rows changing zone |
|---|---|---|---|---|---|---|
| 0.300 | 1.250 | 0.840 | 0.111 | 0.640 | 0.058 | 0 |
| 0.300 | 1.500 | 0.840 | 0.111 | 0.444 | 0.040 | 0 |
| 0.300 | 2.000 | 0.840 | 0.111 | 0.250 | 0.022 | 0 |
| 0.400 | 1.250 | 0.840 | 0.111 | 0.640 | 0.102 | 0 |
| 0.400 | 1.500 | 0.840 | 0.111 | 0.444 | 0.071 | 0 |
| 0.400 | 2.000 | 0.840 | 0.111 | 0.250 | 0.040 | 0 |
| 0.500 | 1.250 | 0.840 | 0.111 | 0.640 | 0.160 | 0 |
| 0.500 | 1.500 | 0.840 | 0.111 | 0.444 | 0.111 | 0 |
| 0.500 | 2.000 | 0.840 | 0.111 | 0.250 | 0.062 | 0 |
| 0.600 | 1.250 | 0.840 | 0.111 | 0.640 | 0.230 | 0 |
| 0.600 | 1.500 | 0.840 | 0.111 | 0.444 | 0.160 | 0 |
| 0.600 | 2.000 | 0.840 | 0.111 | 0.250 | 0.090 | 0 |
| 0.700 | 1.250 | 0.840 | 0.111 | 0.640 | 0.314 | 0 |
| 0.700 | 1.500 | 0.840 | 0.111 | 0.444 | 0.218 | 0 |
| 0.700 | 2.000 | 0.840 | 0.111 | 0.250 | 0.122 | 0 |
| 0.800 | 1.250 | 0.840 | 0.111 | 0.640 | 0.410 | 0 |
| 0.800 | 1.500 | 0.840 | 0.111 | 0.444 | 0.284 | 0 |
| 0.800 | 2.000 | 0.840 | 0.111 | 0.250 | 0.160 | 0 |

## Score Weight Sweep

| weight on resolved | row rank correlation | branch rank correlation | distinct scores |
|---|---|---|---|
| 0.000 | 0.880 | 0.335 | 4 |
| 0.050 | 0.978 | 0.929 | 7 |
| 0.100 | 0.978 | 0.929 | 7 |
| 0.150 | 0.978 | 0.929 | 7 |
| 0.200 | 1.000 | 0.929 | 5 |
| 0.250 | 1.000 | 0.929 | 7 |
| 0.300 | 1.000 | 0.929 | 7 |
| 0.350 | 1.000 | 0.929 | 7 |
| 0.400 | 1.000 | 0.929 | 7 |
| 0.450 | 1.000 | 0.976 | 7 |
| 0.500 | 1.000 | 0.976 | 7 |
| 0.550 | 1.000 | 1.000 | 7 |
| 0.600 | 1.000 | 1.000 | 7 |
| 0.650 | 1.000 | 1.000 | 7 |
| 0.700 | 1.000 | 1.000 | 7 |
| 0.750 | 1.000 | 1.000 | 7 |
| 0.800 | 1.000 | 1.000 | 7 |
| 0.850 | 1.000 | 0.976 | 7 |
| 0.900 | 1.000 | 0.976 | 7 |
| 0.950 | 1.000 | 0.976 | 7 |
| 1.000 | 0.890 | 0.976 | 2 |

## Score Weight Breakpoints

| weights on resolved where two score cells tie | interval around the shipped weight with one fixed order |
|---|---|
| 0.200, 0.286, 0.333, 0.394, 0.474 | 0.474 to 1.000 |

## Formal Status By Solved

| formal status | rows | solved |
|---|---|---|
| proved | 1,648 | 1,648 |
| partial | 16 | 3 |
| statement | 3,638 | 1,752 |
| none | 1,606 | 268 |

## Leakage Ladder

| neighbour rule | groups | ROC AUC | 95% interval |
|---|---|---|---|
| self excluded only, the shipped rule | 6,908 | 0.764 | 0.752 to 0.776 |
| variant family excluded | 3,577 | 0.636 | 0.616 to 0.656 |
| family and near duplicates at 0.98 excluded | 3,523 | 0.635 | 0.612 to 0.657 |
| family and near duplicates at 0.95 excluded | 3,467 | 0.633 | 0.601 to 0.660 |
| family and near duplicates at 0.9 excluded | 3,058 | 0.631 | 0.592 to 0.669 |

## Models Under Grouped Cross-Validation

| model | ROC AUC | 95% interval | Brier score |
|---|---|---|---|
| branch base rate | 0.539 | 0.500 to 0.571 | 0.228 |
| branch, source and kind base rate | 0.674 | 0.646 to 0.698 | 0.202 |
| reach alone | 0.631 | 0.597 to 0.659 | 0.220 |
| branch, source and kind plus reach | 0.700 | 0.671 to 0.724 | 0.200 |

## AUC Gains

| comparison | AUC gain | 95% interval |
|---|---|---|
| reach over branch base rate | 0.094 | 0.069 to 0.121 |
| reach added to branch, source and kind | 0.026 | 0.011 to 0.040 |

## AUC Within Branch

| stratum | rows | solved | ROC AUC | 95% interval | Youden tau | quantile rule tau |
|---|---|---|---|---|---|---|
| applied | 82 | 32 | 0.801 | 0.689 to 0.894 | 0.700 | 0.656 |
| biophysics | 217 | 31 | 0.808 | 0.731 to 0.882 | 0.670 | 0.655 |
| chemistry | 104 | 22 | 0.799 | 0.663 to 0.915 | 0.744 | 0.676 |
| cosmology | 139 | 28 | 0.766 | 0.654 to 0.867 | 0.708 | 0.648 |
| information | 135 | 41 | 0.590 | 0.476 to 0.698 | 0.783 | 0.680 |
| mathematics | 5,803 | 2,331 | 0.589 | 0.555 to 0.624 | 0.848 | 0.793 |
| mind | 139 | 10 | 0.621 | 0.383 to 0.845 | 0.697 | 0.605 |
| physics | 289 | 65 | 0.687 | 0.584 to 0.792 | 0.730 | 0.694 |

## AUC Within Source

| stratum | rows | solved | ROC AUC | 95% interval | Youden tau | quantile rule tau |
|---|---|---|---|---|---|---|
| formal-conjectures | 5,266 | 2,279 | 0.564 | 0.526 to 0.600 | 0.848 | 0.794 |
| other | 359 | 19 | 0.897 | 0.830 to 0.955 | 0.731 | 0.700 |
| wikipedia | 1,283 | 262 | 0.550 | 0.511 to 0.590 | 0.684 | 0.665 |

## AUC Within Kind

| stratum | rows | solved | ROC AUC | 95% interval | Youden tau | quantile rule tau |
|---|---|---|---|---|---|---|
| top-level | 3,577 | 1,247 | 0.711 | 0.678 to 0.737 | 0.828 | 0.732 |
| variant | 3,331 | 1,313 | 0.527 | 0.487 to 0.567 | 0.848 | 0.787 |

## Leave One Branch Out

| held-out branch | rows | solved | ROC AUC | tau from the other branches | solved inside | open inside |
|---|---|---|---|---|---|---|
| applied | 82 | 32 | 0.801 | 0.828 | 0.250 | 0.000 |
| biophysics | 217 | 31 | 0.808 | 0.828 | 0.097 | 0.011 |
| chemistry | 104 | 22 | 0.799 | 0.828 | 0.227 | 0.012 |
| cosmology | 139 | 28 | 0.766 | 0.828 | 0.000 | 0.000 |
| information | 135 | 41 | 0.590 | 0.828 | 0.122 | 0.053 |
| mathematics | 5,803 | 2,331 | 0.589 | 0.697 | 0.993 | 0.989 |
| mind | 139 | 10 | 0.621 | 0.828 | 0.000 | 0.000 |
| physics | 289 | 65 | 0.687 | 0.833 | 0.031 | 0.000 |

## Held-Out Branch Tau

Each tau is Youden's J on the other seven branches, with a bootstrap interval. The pooled row scores every row at the tau fitted without its branch.

| held-out branch | rows | tau from the other branches | 95% interval |
|---|---|---|---|
| applied | 82 | 0.828 | 0.782 to 0.847 |
| biophysics | 217 | 0.828 | 0.789 to 0.848 |
| chemistry | 104 | 0.828 | 0.781 to 0.848 |
| cosmology | 139 | 0.828 | 0.782 to 0.848 |
| information | 135 | 0.828 | 0.783 to 0.848 |
| mathematics | 5,803 | 0.697 | 0.691 to 0.720 |
| mind | 139 | 0.828 | 0.783 to 0.848 |
| physics | 289 | 0.833 | 0.783 to 0.848 |

| pooled held-out measure | value | 95% interval |
|---|---|---|
| tpr | 0.913 | 0.899 to 0.934 |
| fpr | 0.792 | 0.769 to 0.816 |
| youden_j | 0.122 | 0.096 to 0.148 |

## Calibration

| decile | rows | reach from | reach to | mean reach | solved share | predicted share |
|---|---|---|---|---|---|---|
| 1 | 691 | 0.513 | 0.700 | 0.651 | 0.114 | 0.131 |
| 2 | 691 | 0.701 | 0.773 | 0.741 | 0.258 | 0.237 |
| 3 | 691 | 0.773 | 0.799 | 0.788 | 0.333 | 0.314 |
| 4 | 691 | 0.799 | 0.815 | 0.808 | 0.385 | 0.350 |
| 5 | 691 | 0.815 | 0.828 | 0.821 | 0.342 | 0.377 |
| 6 | 691 | 0.828 | 0.839 | 0.833 | 0.391 | 0.401 |
| 7 | 691 | 0.839 | 0.850 | 0.845 | 0.397 | 0.425 |
| 8 | 691 | 0.850 | 0.863 | 0.857 | 0.491 | 0.449 |
| 9 | 690 | 0.863 | 0.881 | 0.871 | 0.457 | 0.480 |
| 10 | 690 | 0.881 | 0.950 | 0.903 | 0.541 | 0.546 |

## Derived Tau

| criterion | tau | 95% interval | solved inside | open inside | Youden J | precision |
|---|---|---|---|---|---|---|
| youden | 0.828 | 0.781 to 0.847 | 0.615 | 0.433 | 0.182 | 0.455 |
| fixed_fpr_0.1 | 0.874 | 0.869 to 0.880 | 0.185 | 0.100 | 0.085 | 0.521 |
| fixed_fpr_0.2 | 0.856 | 0.852 to 0.862 | 0.342 | 0.200 | 0.142 | 0.502 |
| quantile_rule | 0.773 | 0.766 to 0.781 | 0.900 | 0.741 | 0.159 | 0.417 |
| shipped | 0.791 | n/a | 0.847 | 0.679 | 0.168 | 0.423 |

## Shipped Frontier At Proposed Values

| proposal | tau | inside | outside | reachable | beyond | unsampled | rows changing zone | branch rank correlation | growth top 20 kept | edge top 20 kept |
|---|---|---|---|---|---|---|---|---|---|---|
| tau_youden | 0.828 | 4,508 | 2,400 | 1,948 | 2,400 | 0 | 1,032 | 1.000 | 2 | 0 |
| tau_fixed_fpr_0.1 | 0.874 | 3,101 | 3,807 | 541 | 3,807 | 0 | 2,439 | 0.867 | 1 | 0 |
| min_branch_solved_20 | 0.791 | 5,540 | 1,368 | 2,980 | 1,239 | 129 | 129 | 1.000 | 13 | 20 |

## Time Split

| cutoff | solved by cutoff | tested, dated | solved later | ROC AUC | 95% interval | branch base rate AUC | 95% interval | AUC gain | 95% interval | AUC with undated rows |
|---|---|---|---|---|---|---|---|---|---|---|
| 2005 | 172 | 322 | 54 | 0.698 | 0.628 to 0.768 | 0.459 | 0.380 to 0.543 | 0.239 | 0.111 to 0.363 | 0.782 |
| 2015 | 219 | 360 | 44 | 0.697 | 0.618 to 0.776 | 0.491 | 0.394 to 0.590 | 0.206 | 0.037 to 0.375 | 0.779 |
| 2021 | 269 | 491 | 20 | 0.796 | 0.701 to 0.882 | 0.409 | 0.299 to 0.530 | 0.388 | 0.186 to 0.564 | 0.856 |

## Time Split Against Source Base Rate

| cutoff | source base rate AUC | 95% interval | AUC gain of reach | 95% interval |
|---|---|---|---|---|
| 2005 | 0.574 | 0.492 to 0.663 | 0.123 | 0.012 to 0.230 |
| 2015 | 0.810 | 0.726 to 0.884 | -0.113 | -0.210 to -0.017 |
| 2021 | 0.930 | 0.883 to 0.969 | -0.134 | -0.242 to -0.032 |

## Time Split Sources

| cutoff | source list | tested | solved later |
|---|---|---|---|
| 2005 | https://web.archive.org/web/2007/http://www.sciencemag.org/cgi/content/full/309/5731/78b | 117 | 4 |
| 2005 | formal-conjectures | 71 | 7 |
| 2005 | tools/solvability-atlas/problems.tsv | 57 | 8 |
| 2005 | https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics | 19 | 15 |
| 2005 | https://en.wikipedia.org/wiki/Hilbert's_problems | 17 | 0 |
| 2005 | https://en.wikipedia.org/wiki/Smale's_problems | 14 | 0 |
| 2005 | https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_physics | 10 | 10 |
| 2005 | https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_neuroscience | 2 | 0 |
| 2015 | https://web.archive.org/web/2007/http://www.sciencemag.org/cgi/content/full/309/5731/78b | 114 | 1 |
| 2015 | formal-conjectures | 84 | 4 |
| 2015 | tools/solvability-atlas/problems.tsv | 60 | 7 |
| 2015 | https://catdir.loc.gov/catdir/toc/ecip057/2005003411.html | 23 | 0 |
| 2015 | https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics | 19 | 15 |
| 2015 | https://en.wikipedia.org/wiki/Hilbert's_problems | 17 | 0 |
| 2015 | https://en.wikipedia.org/wiki/Smale's_problems | 14 | 0 |
| 2015 | https://en.wikipedia.org/wiki/Xprize_Foundation | 8 | 5 |
| 2021 | https://web.archive.org/web/2023id_/https://www.science.org/do/10.1126/resource.2499249/full/sjtu-booklet.pdf | 122 | 0 |
| 2021 | https://web.archive.org/web/2007/http://www.sciencemag.org/cgi/content/full/309/5731/78b | 113 | 0 |
| 2021 | formal-conjectures | 85 | 3 |
| 2021 | tools/solvability-atlas/problems.tsv | 60 | 4 |
| 2021 | https://pubs.acs.org/toc/achre4/50/3 | 26 | 0 |
| 2021 | https://catdir.loc.gov/catdir/toc/ecip057/2005003411.html | 23 | 0 |
| 2021 | https://en.wikipedia.org/wiki/Hilbert's_problems | 17 | 0 |
| 2021 | https://en.wikipedia.org/wiki/Smale's_problems | 14 | 0 |

## Time Split Tau

Tau is picked from the snapshot at the cutoff and scored on the dated rows that were open then.

| cutoff | criterion | tau | later solved inside | still open inside | precision | rows inside |
|---|---|---|---|---|---|---|
| 2005 | youden | 0.680 | 0.833 | 0.530 | 0.241 | 187 |
| 2005 | quantile_rule | 0.639 | 0.926 | 0.757 | 0.198 | 253 |
| 2005 | fixed_fpr_0.1 | 0.791 | 0.093 | 0.075 | 0.200 | 25 |
| 2005 | fixed_fpr_0.2 | 0.773 | 0.222 | 0.123 | 0.267 | 45 |
| 2015 | youden | 0.693 | 0.818 | 0.487 | 0.190 | 190 |
| 2015 | quantile_rule | 0.639 | 0.955 | 0.797 | 0.143 | 294 |
| 2015 | fixed_fpr_0.1 | 0.809 | 0.273 | 0.060 | 0.387 | 31 |
| 2015 | fixed_fpr_0.2 | 0.786 | 0.364 | 0.136 | 0.271 | 59 |
| 2021 | youden | 0.697 | 0.900 | 0.431 | 0.081 | 221 |
| 2021 | quantile_rule | 0.665 | 0.950 | 0.639 | 0.059 | 320 |
| 2021 | fixed_fpr_0.1 | 0.807 | 0.350 | 0.064 | 0.189 | 37 |
| 2021 | fixed_fpr_0.2 | 0.782 | 0.450 | 0.130 | 0.129 | 70 |
