# MNEMOSYNE validation record

The reference dataset at the repository root is the dataset used in the paper. The fresh Linux run is recorded separately under rerun/. The original experimental files are preserved. The reproduction notes were renamed and their checksum refreshed.

## Scope

The complete single cell was executed as Python on Linux with a noninteractive plotting backend. NASA sources and Moving AI input archives were supplied from a local cache and checked against the digests in the code. Compilation, model generation, exact comparisons, subprocess profiling and figure rendering ran locally. Browser downloads and the Google Colab user interface were not tested. No physical flight computer or flight telemetry was used.

## Acceptance checks

| Check | Observed result |
|---|---|
| Three-history brute-force test | All 128 subsets of the seven nonempty masks passed |
| CLI error handling | Five malformed inputs rejected and two boundary cases handled |
| Certificate corruption | Invalid label, altered mask, redundant policy and false infeasibility list rejected |
| Time-stepped Z3 checker | 196 feasible optima and 44 infeasible cases verified |
| Ordinary pairwise relaxation | 128 code underestimates and 81 bit-width underestimates in 196 feasible cases |
| Probe analysis | 3,407,820 groups per arm. Probe-aware false accepts were 0 with all actions available and 1,770 with an outage |
| Greedy order sensitivity | 32 orders per feasible case, 6,272 total |
| Adapted street tasks | 30 maps. Optimal widths tied on all maps. Two returned colorings failed the common-policy test |
| Native cFS integration | One power-on and two processor resets. All 27 payload checks passed |
| Storage | Nine write sequences checked against recorded offsets and byte counts |
| Resource measurements | 784 solver processes plus 196 independent verification processes |
| Paper graphics | Three PNGs regenerated from the reference data and diagram code, identical to the manuscript assets |

## Audit trail

Run `python validate.py` to verify the reference evidence and `python test_negative.py` for rejection tests. Run `python compare_run.py` to compare the two runs. The rerun folder contains fresh timing tables, reset logs, summary, checks and a list of digests for unchanged files. To avoid duplicate datasets, files with identical contents are kept once at the repository root. The recorded digests are consistency checks. Re-executing the notebook is the independent way to reproduce them.

Performance varies by host. The original resource profile used a separate Linux machine from the original Colab sweep. The fresh run times are kept separate, with the host recorded in rerun/host.json. A valid graph coloring may change under tie breaking. The certificate checker uses a solver to establish minimality and does not rely on a precomputed proof trace.
