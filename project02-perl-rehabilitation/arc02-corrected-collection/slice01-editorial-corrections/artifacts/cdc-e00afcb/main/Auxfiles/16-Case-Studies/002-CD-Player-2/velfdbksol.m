
%	VelFdbksol.m
%	This program calculates the torque in CD player with velocity feedback.
%	The differential equation used to model the system is:
%
%		Itot dv/dt =  - (Bm + G) v + G r
% 
%	This equation is stored in a separate m-file `EqVelFdbk_sol.m' called by this 
%	program (a tedious MATLAB detail).
%
clear variables
%
%	Declare global parameters (a MATLAB detail).
%
global Itot Bm r G
%
%	Input parameter values.
%
Itot = input('Enter the total moment of inertia "I(CD) + I(rotor)" in SI units: ');
Bm =  input('Enter the linear friction coefficient Bm in SI units: ');
ss = input('Enter the steady-state speed in rad/sec ');
G =  input('Enter the value of the gain G in SI units: ');
%
%	Input initial condition.
%
v0 = input('Enter the initial angular velocity in rad/sec: ');
%
%	Input integration time.
%
tspan = input('Enter time interval of integration in seconds: ');
%
% Calculate r
%
r= (( Bm + G ) / G) * ss;
%
%	Call a numerical integration algorithm.
% 
[t,v] = ode45('EqVelFdbksol', tspan, v0);
%
%   Calculate motor torque
%
Tm = G * ( r - v );
%	Plot the results.
%
plot(t,Tm)
xlabel('Time [seconds]')
ylabel('Motor Torque [Newton meters]')
title('Time History of Motor Torque')
grid\\
