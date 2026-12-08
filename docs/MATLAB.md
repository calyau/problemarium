# MATLAB examples: tested Octave runtime

The repository contains teaching scripts written for MATLAB. This page records the tested GNU Octave compatibility path for selected examples; it does not certify MathWorks MATLAB, Simulink, or the mathematics of every archived script.

## Runtime check

Use GNU Octave 11.3.0 with the `control` package 4.3.0 and a graphics backend that supports headless output (the recorded run used gnuplot 6.0.6). The regression harness uses only Python's standard library and the Octave executable. It copies tracked inputs into a private temporary tree, runs scripts there, and writes logs, parser results, JSON measurements, and plots to a fresh output directory. It checks that all original source bytes and modes remain unchanged during a test run.

From the repository root, choose a new empty output directory and run:

```sh
mkdir -p /private/tmp/problemarium-matlab-run-01
python3 t/test_matlab_runtime.py \
  --source . \
  --output /private/tmp/problemarium-matlab-run-01 \
  --octave /opt/homebrew/bin/octave-cli
```

The output directory must be empty when the harness starts and must be outside the selected source tree. The harness checks physical directory ancestry before creating output and keeps its temporary input snapshot under that validated output directory; it does not use `TMPDIR` for private copies. A nonzero exit means a required parser, script, driver, analytical, graphics, or source-preservation assertion failed; inspect `parse-console.txt`, `parse-results.json`, `eligible-runs/*/console.txt`, `drivers/*/console.txt`, `callback-console.txt`, and `plots/*/console.txt`. The harness derives its path and duplicate-content populations from `git ls-files`; it does not bake current file counts into its selector. Its `--skip-population-runs` switch is for local harness debugging only and does not satisfy the full runtime check.

Run the stdlib output-boundary regressions separately with `python3 -B -m unittest -v t.test_matlab_runtime`. They check that source, child, symlink, and supported case aliases are rejected before writes, that external sibling paths remain usable, and that a hostile source-local `TMPDIR` receives no temporary copies. The hostile-`TMPDIR` fixture intentionally stops later when its minimal Git source lacks the full alternate/zip population; that fixture is a boundary check, not a numerical runtime pass.

The parser calls Octave's internal `__parse_file__` as an audit probe. That helper is not a stable public Octave API. The parser projection includes ordinary `.m` files, tracked `.mnot`/`.mfile`/`.asv` alternatives, and `.m` members extracted from tracked zip files. At the MATLAB-repair slice pin, the source contained 100 ordinary `.m` paths, 13 alternate paths, one `.m` zip member, and 54 distinct `.m` byte contents. The corrected saved books add 40 nested `archive/Auxfiles/...` `.m` copies from those existing teaching sources; after those exports are installed, the ordinary-path projection contains 140 paths, while the 40 copies preserve the same bytes and do not add unique content. The saved nested copies now live under `books/main/Auxfiles/`, and the historical flat copies under `old/archive/Auxfiles/`. The selector derives the live path/content populations rather than enforcing these counts as permanent limits. The damaged historical `old/Old and Unused Files/Working Files/hw2_prob1.asv` remains a known parser-failure exclusion; other parse failures are reported as test failures. A separate eligibility pass deduplicates ordinary scripts by content and excludes interactive drivers and function callbacks, which receive explicit fixtures. At the MATLAB-repair slice pin, that pass selected 33 noninteractive scripts; the actual run result records the derived population and each path.

The test process disables startup/site/history files, runs each eligible script in a fresh process, disables pauses, and makes figures invisible. A documented Octave `defaultfigurecreatefcn` callback selects gnuplot for newly created figures so legacy scripts that contain their own `print` commands can still export in this headless setup. The callback does not replace a script or its calculations.

## Covered examples and bounds

The harness runs all six interactive drivers with controlled input. For the duration-based drivers, it checks `T > 0` as a finite real numeric scalar and verifies that each invalid input is rejected with `Problemarium:InvalidDuration` before `ode45` is reached. Invalid test values are `0`, `-1`, `NaN`, `Inf`, `1+1i`, `[0 1]`, `[]`, and quoted text. A `uint8(1)` duration checks that an accepted non-double numeric scalar is converted to a double integration interval.

The blocked-springs run uses stiffness `1e6 N/m` and `T=0.2 s`; the crashworthiness run uses damping ratio `0.1` and `T=0.5 s`; the engine-block run uses `Omega=30 rad/s` and `T=0.2 s`. Each must start at zero, end at `T`, return a finite two-state response, and remain within these default-solver absolute errors against its analytical response:

| Driver | Displacement/state 1 | Velocity/state 2 |
| --- | ---: | ---: |
| Blocked springs | `< 1e-6` | `< 3e-5` |
| Crashworthiness | `< 5e-4` | `< 1e-2` |
| Engine block | `< 5e-7` | `< 5e-5` |

The engine's small velocity response has a larger relative default-solver error than its absolute error suggests. These checks retain the teaching scripts' default solver tolerances; they do not claim uniform relative accuracy.

The car and car-solution examples use `m=2 kg`, `alpha=10°`, `b=0.4 kg/s`, zero initial velocity, and output times `[0,0.5,1,1.5,2] s`; the solution driver is also seeded with stale global mass `999` to verify that the entered mass reaches its callback. The CD-player example uses `I=2`, `Bm=0.5`, steady speed `10 rad/s`, `G=1.5`, and the same output vector. A second run of each interval driver starts at `t=1 s` with nonzero initial velocity and requested output points `[1,1.5,2] s`, checking that the start and requested output times are preserved. The car/carsol velocity error bound is `< 1e-6`; the CD-player bound is `< 1e-4`.

Ten callbacks, including the repaired engine-block callback, are compared at 201 points against independent analytical responses using `RelTol=1e-10` and `AbsTol=1e-12`; the maximum absolute state error must be `< 1e-7`. These tight callback fixtures are separate from the default-tolerance driver measurements. The harness also retains the historical missing-global and scalar-time-span negative controls.

The actual transfer-function script is run and its plotted step response is compared with a partial-fraction reference. The actual rooftop-antenna script is run; its plotted pole locations are checked against the script's unchanged transfer function and the marker is checked for lowercase `x`. The repaired spring-mass script is run and its plot is captured. The six interactive driver plots and these three compatibility plots are saved under the chosen output directory for visual inspection.

## Attribution and limits

The examples' teaching content and mathematics are by David Trumper, `<trumper@mit.edu>`. Octave compatibility repairs and the test harness are AI-assisted maintenance committed by Duncan McGreggor. This attribution does not claim David personally executed or reviewed the Octave checks. The selected numerical fixtures cover the listed parameters and intervals; they do not certify every model regime, every historical file, or native MATLAB/Simulink behavior.
