
% 'EqEngStartsol.m'  Provides equation of motion for initial transient
% to be integrated by script 'EngStart-sol.m'
function Xdot = EqEngStartsol(t,X)

global m k b fa Om

Xdot = [ 0  1 ; -k/m -b/m ]*X + [ 0 ; fa/m*sin(Om*t)];

\end{verbatim}