
% 'EngStartsol.m', a MATLAB script that produces plots of
%   (i) position vs. time
%  (ii) input power vs. time
% (iii) dissipated power vs. time
%  (iv) power flow into storage vs. time
% for the response of an engine block, with mass m, stiffness k, 
% and damping parameter b, when the system starts from initial conditions 
% y = 0 and v = 0 under the action of a suddenly applied sinusoidal force 
% fa sin OMEGA t, at t = 0.

clear variables
global m k b fa Om
% Input parameters
m = 90.7; %input('Enter the mass "m" in kilograms ');
k = 3.152e6; %input('Enter the stiffness "k" in Newtons/meter ' );
b = 350; %input('Enter the damping constant "b" in kilograms/sec ');
fa= 8.90; %input('Enter the magnitude "fa" of the suddenly applied force in Newtons ');
Om= input('Enter the frequency OMEGA of the suddenly applied force in rad/sec ');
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
[t,X] = ode45(@EqEngStartsol, tspan, X0);
% Construct power variables
Pin = fa * sin(Om*t) .* X(:,2);
Pdiss = b*X(:,2).^2;
Pstored = Pin - Pdiss;
% Plot results
subplot(221),plot(t,X(:,1)), title('History of Displacement'),
xlabel('Time  [Seconds]'), ylabel('Displacement  [meters]'), pause

subplot(222),plot(t,Pin), title('History of Power Input'),
xlabel('Time  [Seconds]'), ylabel('Power Input [Watts]'), pause 

subplot(223),plot(t, Pdiss), title('Power Dissipated'),
xlabel('Time [Seconds]'), ylabel('Power Dissipated [Watts]'), pause

subplot(224),plot(t, Pstored), title('History of Power Stored'),
xlabel('Time [Seconds]'), ylabel('Power Flow into Storage [Watts]')
