clear all; close all;
Km=10; G=10; J=2; Ra=5;
sys=tf(G*Km,[Ra*J 10*Km G*Km]);
t=[0:0.001:5];
s=pole(sys)
xt=1+1.01*exp(-5*t).*sin(31.22*t-1.73);
figure(1)
subplot(211)

plot(real(s),imag(s),'X')
axis([-10 0 -35 35]); axis square; 
xlabel('Re')
ylabel('Im')
grid
subplot(212)
plot(t,xt)
hold on;
step(sys)
title('x(t)')
xlabel('Time (s)')
ylabel('Amplitude radians')
figure(2)
sys2=tf(Ra,[Ra*J 10*Km G*Km]);
[m,p,w]=bode(sys);
[m2,p2,w2]=bode(sys2);
subplot(211)
semilogx(w,squeeze(20*log10(m)),w2,squeeze(20*log10(m2)))
ylabel('Magnitude dB')
axis([1 1000 -100 20])
subplot(212)
semilogx(w,squeeze(p),w2,squeeze(p2))
xlabel('Frequency r/s')
ylabel('Phase ^o')
axis([1 1000 -180 0])

sys3=tf(G*Km,[Ra*J 10*Km 0])
figure(3)
bode(sys3); grid;
