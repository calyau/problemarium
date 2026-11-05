# First real-Octave harness debug run (preserved)

Command: `python3 t/test_matlab_runtime.py --source . --output /private/tmp/problemarium-matlab-debug-02 --skip-population-runs`  
Runtime: `/opt/homebrew/bin/octave-cli`, Octave 11.3.0, control 4.3.0.  
Result: exit 1. The complete parser pass succeeded for all 100 ordinary `.m` files; the run stopped at driver assertions.

Observed failures retained with their generated wrapper scripts and console output under `drivers/`:

- All three scalar-duration drivers read input into `tspan` while validation referenced `T`; this was a real source defect. The source now assigns `T = input(...)`, validates `T`, then uses `tspan = [0 double(T)]`.
- The CD driver test expected the standalone callback's equilibrium from fixed `r=10`; the actual driver enters steady speed `ss=10` and derives `r`, so its independent reference is `ss + (v0-ss) exp(-((Bm+G)/Itot)(t-t0))`. The harness now uses that driver contract.
- Some Octave figures use the FLTK backend even after selecting gnuplot; exporting through FLTK failed without a visible display. The harness now changes each test figure's Octave `__graphics_toolkit__` to gnuplot before printing. This is test-only and does not change script behavior.
- Invalid-duration assertions failed because the input variable mismatch prevented the intended diagnostic.
- The first harness attempt also failed before parser execution because it asserted an incorrect `.asv` path; the verified path is `Old and Unused Files/Working Files/hw2_prob1.asv`.

These are doer debug observations, not slice acceptance or independent verification. The successful follow-up run will be retained separately.
