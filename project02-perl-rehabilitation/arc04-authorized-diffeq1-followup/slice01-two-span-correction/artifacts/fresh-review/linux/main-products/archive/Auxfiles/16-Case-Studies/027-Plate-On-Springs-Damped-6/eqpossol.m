% 'eqpossol.m'  Provides equation of motion for plate on springs 
% to be integrated by script POS_sol.m

function Xdot = eqpossol(t,X)
global m k b fa
Xdot = [ 0  1 ; -k/m -b/m ]*X + [ 0 ; fa/m ];