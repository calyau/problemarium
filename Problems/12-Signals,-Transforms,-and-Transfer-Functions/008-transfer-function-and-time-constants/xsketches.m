% Plots of the system  response for the following parameter values:

% (i) R1 = 1k, R2 = 9k, C1 = 1µF, C2 = 9µF
% (ii) R1 = 1k, R2 = 9k, C1 = 9µF, C2 = 1µF
% (iii) R1 = 9k, R2 = 1k, C1 = 9µF, C2 = 1µF

'Case (i)'
R1=1e3; R2=9e3; C1=1e-6; C2=9e-6;
K=R1/(R1+R2); tau1=R2*C2; tau2=(R1*R2*(C1+C2)/(R1+R2));
figure(1)
subplot(2,1,1)
casei=tf(K*[tau1 1],[tau2 1])
step(casei)
axis([0 .05 0 1])
subplot(2,1,2)
[z,p,k] = zpkdata(casei)
zero=-1/tau1, pole=-1/tau2 
plot(pole,0,'x',zero,0,'o')
legend('pole location','zero location')
legend('boxoff')
title('Pole locations for case (iii)')
xlabel('Imaginary Axis')
ylabel('Real Axis')

'Case (ii)'
R1=1e3; R2=9e3; C1=9e-6; C2=1e-6;
K=R1/(R1+R2); tau1=R2*C2; tau2=(R1*R2*(C1+C2)/(R1+R2));
figure(2)
subplot(2,1,1)
caseii=tf(K*[tau1 1],[tau2 1])
step(caseii)
axis([0 .05 0 1])
subplot(2,1,2)
[z,p,k] = zpkdata(caseii)
zero=-1/tau1, pole=-1/tau2 
plot(pole,0,'x',zero,0,'o')
axis([-120 -110 -1 1])
legend('pole location','zero location')
legend('boxoff')
title('Pole locations for case (ii)')
xlabel('Imaginary Axis')
ylabel('Real Axis')

'Case (iii)'
R1=9e3; R2=1e3; C1=9e-6; C2=1e-6;
K=R1/(R1+R2); tau1=R2*C2; tau2=(R1*R2*(C1+C2)/(R1+R2));
figure(3)
subplot(2,1,1)
caseiii=tf(K*[tau1 1],[tau2 1])
step(caseiii)
axis([0 .05 0 1])
subplot(2,1,2)
[z,p,k] = zpkdata(caseiii)
zero=-1/tau1, pole=-1/tau2 
plot(pole,0,'x',zero,0,'o')
legend('pole location','zero location')
legend('boxoff')
title('Pole locations for case (iii)')
xlabel('Imaginary Axis')
ylabel('Real Axis')
axis([-1100 0 -1 1])