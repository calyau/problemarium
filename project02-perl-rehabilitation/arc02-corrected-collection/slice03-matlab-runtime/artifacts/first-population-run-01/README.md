# First complete eligible-script population run (preserved)

Command: `python3 t/test_matlab_runtime.py --source . --output /private/tmp/problemarium-matlab-final-01`  
The parser selected 100 ordinary `.m` paths, found 54 distinct contents and derived 33 fresh eligible scripts. All 33 were started in separate Octave processes over scratch copies. Thirty-one completed; `Old and Unused Files/Working Files/hw3_prob1.m` and `Old and Unused Files/Working Files/prob5.m` failed only when their unchanged embedded `print -deps` commands attempted EPS export through FLTK while figures were invisible.

Both complete logs and wrappers are retained under `eligible-runs/`. A private runtime probe confirmed that Octave's `defaultfigurecreatefcn` callback can switch each newly created figure with the documented `graphics_toolkit(handle,'gnuplot')` interface before the script's own print call. The harness now configures that callback per fresh process; the full eligible population must be rerun. This run is a failed doer observation, not acceptance.
