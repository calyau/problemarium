clear all
close all

k=5*10^4
b=2*10^3
m=500
F=500

wn=sqrt(k/m)
zeta=b/(2*sqrt(k*m))
wd=wn*(1-zeta^2)^.5
sigma = zeta*wn

A=-F/k
B=A*sigma/wd

t=[0:.01:3];
hold on
x= A*exp(-sigma*t).*cos(wd*t)+ B*exp(-sigma*t).*sin(wd*t)+F/k;
plot(t,x)

xlabel('t')
ylabel('x(t)')

cd= -.01.*exp(-10.*t)-.1.*t.*exp(-10*t)+.01
plot(t,cd,'.')
legend('Underdamped Response','Critically Damped Response')