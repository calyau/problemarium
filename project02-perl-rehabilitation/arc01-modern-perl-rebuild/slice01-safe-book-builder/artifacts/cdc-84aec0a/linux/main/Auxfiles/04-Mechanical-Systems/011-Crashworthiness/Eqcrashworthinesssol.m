% 'Eqcrashworthinesssol.m'  Adapted from 'eqpos.m'. Provides equation of motion 
% for vehicle impacting barrier  
% to be integrated by script 'crashworthinesssol.m'
function Xdot = Eqcrashworthinesssol(t,X)

global m k b 

Xdot = [ 0  1 ; -k/m -b/m ]*X ;