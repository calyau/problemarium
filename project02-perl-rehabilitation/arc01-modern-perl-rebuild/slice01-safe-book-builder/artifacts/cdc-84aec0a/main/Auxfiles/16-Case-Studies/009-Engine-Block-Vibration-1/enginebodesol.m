
% enginebodesol.m makes Bode Plots for Engine Block Vibration, 
% in terms of the amplitude ratio Z = A(OMEGA)/ A(omega0) and the 
% frequency ratio OMEGA/omega0 (OmRa = Omega Ratio).

clear variables
zeta = 0.01035;

OmRa = logspace(-2, 2, 200);
unity = ones(1,length(OmRa));
Re = unity - OmRa.^2;
Im = 2* zeta *OmRa;
Dsq = Re.^2 + Im.^2;
MagZsq = unity ./ Dsq;
dB = 10* log10(MagZsq);
phi = 57.3 * atan2( -Im , Re );

semilogx(OmRa,dB), title('Magnitude of Response Amplitude Ratio'),
xlabel('Frequency Ratio, OMEGA/omega0   [dimensionless]'),
ylabel('|Z(OMEGA)/Z(0)|, Decibels   [dimensionless] '),
pause 

semilogx(OmRa, phi), title('Phase Angle of Response'),
xlabel('Frequency Ratio, OMEGA/omega0   [dimensionless]'),
ylabel('Phase angle   [degrees]')