%Script for part D
keq=10000
beq=10
m=1

wn=100
zeta=.05
wd=wn*(1-zeta^2)^.5
sigma = zeta*wn
A=10^(-2)
B=A*sigma/wd

t=[0:.001:1.5];

x= A*exp(-sigma*t).*cos(wd*t)+ B*exp(-sigma*t).*sin(wd*t);
plot(t,x)
xlabel('t')
ylabel('x(t)')
