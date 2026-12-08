clc;
clear all;
close all;
m=500;
k=5e4;
c=2e3;
wn=sqrt(k/m)
z=c/2/sqrt(k*m)
wd=wn*sqrt(1-z^2)
sig=z*wn
A= c/m/wd - z*wn/wd
t=0:0.01:3;
y1=1+A*exp(-sig*t).*sin(wd*t)-exp(-sig*t).*cos(wd*t);
maxa=c^2/m^2
%break;
c=2*sqrt(k*m)

z=c/2/sqrt(k*m)
wd=wn*sqrt(1-z^2)
sig=z*wn
y2=1-exp(-sig*t)+(c/m-wn).*t.*exp(-sig*t);
maxa=c^2/m^2
figure;
plot(t,y1,'k-',t,y2,'k.');
xlabel('Time [sec]');
ylabel('Displacement [m]');
legend('Underdamped Step Response','Crtically Damped Step Response');
print -deps hw3_prob1
