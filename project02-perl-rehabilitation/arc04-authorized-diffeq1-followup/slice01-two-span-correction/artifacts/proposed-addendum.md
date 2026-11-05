# Differential Equations 1 — authorized correction addendum

Status: authorized, application and independent output validation pending. Separate from the earlier six-file editorial report, which remains frozen. Duncan McGreggor explicitly authorized these two previously held P2-12 edits on2026-11-05 as relayed by the root coordinator. This is Duncan's content disposition, not a claim David personally approved/executed these new edits. Underlying mathematics/teaching material remains David Trumper <trumper@mit.edu>; maintenance/report preparation is AI-assisted under Duncan's direction.

Baseline:4b51208eea7a47f1772775b5aab9b857270cac08. Sole teaching source: Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex. Preserve legacy CRLF and every other byte/mode.

1. Before: `500c_1s_1e^{s_1t}1000c_1e^{s_1t}&=0`.
   After: `500c_1s_1e^{s_1t}+1000c_1e^{s_1t}&=0`.
   The supplied model is500y'+1000y=0 and the next existing line factors(500s1+1000)c1exp(s1t)=0. The plus restores the shown substitution; s1=-2, the solution, constants, thresholds and plots do not change.
2. Before prose token: `diff2sol.m`. After: `diffplot1sol.m`, the actual script already present and downloaded for this problem. Its unchanged code y(t)=10exp(-6)exp(-2t) satisfies500y'+1000y=0 and y(-3)=10. This is filename attribution, not a new model or plot.

No Msource, plot, other mathematical line or answer is changed. Original report/patch remain unchanged; this addendum receives its own actual applied content commit and validation fields after execution. The main book must be regenerated and checked; staged book/downloads remain exact accepted bytes. Complete actual old/new output differences and validation limits will be recorded rather than assuming page/byte parity or claiming whole-corpus mathematics/nativeMATLAB certification.
