# Follow-on real-Octave harness debug runs (preserved)

All runs used the then-current private-copy harness and `--skip-population-runs`; none is the final full gate. The source snapshots and command scripts were private scratch copies; the driver wrappers, logs, plots, parser results and callback results are retained here where produced.

- `/private/tmp/problemarium-matlab-debug-03`: duration/interval drivers and invalid-duration cases completed after source/oracle correction; actual `tfsol` oracle failed on vector matrix dimensions. Command was `python3 t/test_matlab_runtime.py --source . --output /private/tmp/problemarium-matlab-debug-03 --skip-population-runs`.
- `/private/tmp/problemarium-matlab-debug-04`: same driver gates passed; the `tfsol` oracle passed, then the `xp4` check failed because a local Octave helper function was not visible from a script. Command used the same harness with output `/private/tmp/problemarium-matlab-debug-04`.
- `/private/tmp/problemarium-matlab-debug-05`: all targeted driver, invalid-duration, tight-callback, and actual plot checks reached completion; the harness failed at final report serialization because Octave encoded a non-scalar names struct as a repeated JSON struct array. Command used the same harness with output `/private/tmp/problemarium-matlab-debug-05`.

The backend was then changed to Octave's documented `graphics_toolkit(figure_handle,'gnuplot')` API, and callback result serialization now emits one scalar struct. These debug runs remain doer observations; current final proof must rerun with the current harness and must include all fresh eligible scripts.
