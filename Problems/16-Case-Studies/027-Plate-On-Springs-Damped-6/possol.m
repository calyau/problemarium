% 'possol.m' A MATLAB script for Plate On Springs. Produces plots of
%   (i) position vs. time
%  (ii) velocity vs. time
% (iii) velocity vs. position
% for the response of a steel plate on springs, with mass m, stiffness k, 
% and damping parameter b, when the plate starts from initial conditions 
% y = y0 and v = v0 under the action of a suddenly applied force fa at t = 0.

clear variables
global m k b fa
% Input parameters
m = input('Enter the mass "m" in kilograms ');
k = input('Enter the stiffness "k" in Newtons/meter ' );
b = input('Enter the damping constant "b" in kilograms/sec ');
fa= input('Enter the magnitude "fa" of the suddenly applied force in Newtons ');
%	Input initial conditions.
y0= input('Enter the initial displacement from equilibrium, in meters ');
v0= input('Enter the initial velocity, in meters/second ');
tspan = input('Enter the duration "T" of the desired time history, in seconds ');
X0 = [ y0 ; v0 ];
% Integrate equations of motion
[t,X] = ode45('eqpossol', tspan, X0);
% Plot results
plot(t,X(:,1)), title('Time History of Displacement'),
xlabel('Time  [Seconds]'), ylabel('Displacement  [meters]'), pause
plot(t,X(:,2)), title('Time History of Velocity'),
xlabel('Time  [Seconds]'), ylabel('Velcity  [meters/second]'), pause 
plot(X(:,1), X(:,2)), title('Velocity  vs. Displacement'),
xlabel('Displacement  [meters]'), ylabel('Velcity  [meters/second]')