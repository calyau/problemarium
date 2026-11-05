
%Script for plotting Bode plots for Problem Sliding Damped

Om = logspace(-3, 1, 200);
unity = ones(1,length(Om));
M = 0.1 ./ sqrt( unity + ( 10 .* Om).^2);
loglog(Om, M), title('Magnitude of Response Amplitude'),
xlabel('Frequency  [radians/second]'),
ylabel('Magnitude of Response Amplitude  [meters/second] '),
pause 
phi = -57.3*atan(10 * Om);
semilogx(Om, phi), title('Phase Angle of Response'),
xlabel('Frequency  [radians/second]'),
ylabel('Phase angle  [degrees]')