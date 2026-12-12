% 'Eqblockedspringssol.m'  Adapted from 'eqpos.m'. Provides equation of motion 
% for vehicle with unblocked or blocked springs 
% to be integrated by script 'blockedsprings_sol.m'
function Xdot = Eqblockedspringssol(t,X)

global m k b fa

Xdot = [ 0  1 ; -k/m -b/m ]*X + [ 0 ; fa/m ];