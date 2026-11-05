% crashworthinesssol.m MATLAB Script adapted from pos.m which was
% MATLAB script for Problem 3 in 2.003 Assignment 5. Produces plots of
%   (i) displacement vs. time
%	(ii) deceleration vs. time
%	(iii) force on barrier vs. time
% for the response of vehicle, with mass m= 907.2 kg, 
% stiffness k = 780500 N/m, and damping ratio zeta, 
% when the vehicle impacts barrier with initial conditions 
% x = 0 and v = 4.470 m/s  at t = 0.

clear variables
global m k b 
% Input parameters
m = 907.2;
k = 780500;
zeta = input('Enter the damping ratio, zeta ');
b = 2*zeta*29.33*907.2;
%	Input initial conditions.
x0= 0;
v0= 4.470;
tspan = input('Enter the duration "T" of the desired time history, in seconds ');
if ~(isnumeric(T) && isreal(T) && isscalar(T) && ...
        ~isnan(T) && ~isinf(T) && T > 0)
    error('Problemarium:InvalidDuration', ...
        'T must be a positive finite real numeric scalar.');
end
tspan = [0 double(T)];
X0 = [ x0 ; v0 ];
% Integrate equations of motion
[t,X] = ode45(@Eqcrashworthinesssol, tspan, X0);
% Obtain outputs
disp = X(:,1);
decel = (k/m)*X(:,1) + (b/m)*X(:,2);
fbarr = m*decel;
% Plot results
plot(t,disp), title('Time History of Displacement'), grid,
xlabel('Time  [Seconds]'), ylabel('Displacement  [meters]'), pause
plot(t,decel), title('Time History of Deceleration'), grid,
xlabel('Time  [Seconds]'), ylabel('Deceleration  [meters/sec sqd]'),pause
plot(t, fbarr), title('Time History of Force on Barrier'), grid
xlabel('Time  [Seconds]'), ylabel('Force  [Newtons]'), 