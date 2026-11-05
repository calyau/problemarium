# Final combined MATLAB/Octave runtime run

**Command:** `python3 t/test_matlab_runtime.py --source . --output /private/tmp/problemarium-matlab-final-03`  
**Runtime:** `/opt/homebrew/bin/octave-cli`, GNU Octave 11.3.0, control 4.3.0, gnuplot backend.  
**Disposition:** doer-attested full run; independent CDC reproduction remains pending.

`test-results.json` records 100 ordinary `.m` paths, 54 distinct ordinary contents, 13 alternate tracked paths, one `.m` member in the tracked zip, and 114 parser inputs. All ordinary paths parsed. The single expected parser failure is the documented damaged historical `Old and Unused Files/Working Files/hw2_prob1.asv`; the other 113 inputs parsed.

The derived eligible set contains 33 distinct noninteractive ordinary scripts; all 33 completed in separate fresh Octave processes. The actual drivers/callbacks, their controlled-input wrappers and logs, three compatibility plots, six driver plots, and parser outputs are included. All 34 driver checks passed, including 24 invalid-duration cases; ten tight callback errors and historical negative controls are recorded in `callback-results.json`. `source-identity.json` contains the starting path/hash/mode snapshot for 1,874 tracked and allowed target files, and the harness records that tests left source unchanged.

The private input snapshot directories used during execution were temporary and have been removed. `parse-inputs.json` retains their original paths plus each source-input hash/size; the current source commit will independently bind the committed bytes. This evidence is the final current-candidate combined run, not independent review or native MATLAB/Simulink certification.
