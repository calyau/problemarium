%diff2sol.m, script for Archive Problem Differential Equations 2
figure(1)
k=10000;
m=1;
b=10;
wn=sqrt(k/m);
zeta=b/(2*sqrt(k*m));
wd=wn*sqrt(1-zeta^2);
sigma=zeta*wn
s1=-sigma+j*wd
s2=-sigma-j*wd
t=[-.5:.001:1];
%To solve for c1 and c2, the following may be used:
%c1 and c2 can also be solved manually
%Bx=C
t1=.1;
B=[exp(-t1*sigma)*cos(wd*t1) exp(-t1*sigma)*sin(wd*t1);
-sigma*exp(-t1*sigma)*cos(wd*t1)-wd*sin(wd*t1)*exp(-sigma*t1) -sigma*exp(-t1*sigma)*sin(wd*t1)+wd*cos(wd*t1)*exp(-sigma*t1)]
C=[-3
0];
x=inv(B)*C
c1=x(1)
c2=x(2)
y=c1*exp(-sigma*t).*cos(wd*t)+c2*exp(-sigma*t).*sin(wd*t);
plot(t,y)
title('d^2y/dt^2+10dy/dt+10000y=0 with dy/dt(0.1 s)=0 m/s and y(0.1 s)= -3 m')
xlabel('time (s)')
ylabel('position (m)')
figure(2)
t=[.1:.001:1];
y=c1*exp(-sigma*t).*cos(wd*t)+c2*exp(-sigma*t).*sin(wd*t);
plot(t,y)
title('d^2y/dt^2+10dy/dt+10000y=0 with dy/dt(0.1 s)=0 m/s and y(0.1 s)= -3 m')
xlabel('time (s)')
ylabel('position (m)')