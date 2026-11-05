% 'eqpos.m'  Provides equation of motion for plate on springs 
% to be integrated by script POS.m

function Xdot = eqpos(t,X)
global m k b fa
Xdot = [ 0  1 ; -k/m -b/m ]*X + [ 0 ; fa/m ];