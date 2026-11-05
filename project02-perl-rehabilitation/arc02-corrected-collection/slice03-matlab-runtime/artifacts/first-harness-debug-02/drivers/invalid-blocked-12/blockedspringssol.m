% Produces plots of
%   (i) position vs. time
% for the response of vehicle, with mass m, stiffness k, 
% and damping parameter b, when the vehicle starts from initial conditions 
% y = 0 and v = 0 under the action of a suddenly applied force 
% fa = 1000 pounds ( 4448 Newtons) at t = 0.

clear variables
global m k b fa
% Input parameters
m = 1134;
k = input('Enter the stiffness "k" in Newtons/meter ' );
b = 19930;
fa= 4448;
%	Input initial conditions.
y0= 0;
v0= 0;
tspan = input('Enter the duration "T" of the desired time history, in seconds ');
if ~(isnumeric(T) && isreal(T) && isscalar(T) && ...
        ~isnan(T) && ~isinf(T) && T > 0)
    error('Problemarium:InvalidDuration', ...
        'T must be a positive finite real numeric scalar.');
end
tspan = [0 double(T)];
X0 = [ y0 ; v0 ];
% Integrate equations of motion
[t,X] = ode45(@Eqblockedspringssol, tspan, X0);
% Plot results
plot(t,X(:,1)), title('Time History of Displacement'),
xlabel('Time  [Seconds]'), ylabel('Displacement  [meters]'), pause