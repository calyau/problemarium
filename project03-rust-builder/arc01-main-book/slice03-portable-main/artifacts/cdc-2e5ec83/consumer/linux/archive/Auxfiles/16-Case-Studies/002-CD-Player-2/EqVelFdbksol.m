
% 	EqVelFdbksol.m
%	This function, which is called by the program `VelFdbk.m', contains the 
%	equation of motion of a CD player with velocity feedback.
%
% 	Introduce  V_dot, the time derivative of v.
%
function V_dot = EqVelFdbksol(t,v)
%
%	Declare global parameters (a MATLAB detail).
%
global Itot Bm r G
%
%	The mathematical model of velocity feedback applied to the CD player 
% provides an equation for V_dot.
%
V_dot = -((Bm + G)/Itot)*v + (G / Itot) * r;
%
%	That's all there is to it!

