clc;
clear all;
close all;
m=1;
k=1;
wn=sqrt(k/m);
t=0:0.01:40;
b=0.02;
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x1=sig/wd.*exp(-sig.*t) .*sin(wd.*t)+exp(-sig.*t).*cos(wd.*t);

b=0.2;
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x2=sig/wd.*exp(-sig.*t) .*sin(wd.*t)+exp(-sig.*t).*cos(wd.*t);
b=0.5;
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x3=sig/wd.*exp(-sig.*t) .*sin(wd.*t)+exp(-sig.*t).*cos(wd.*t);
b=2;
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x4=exp(-sig.*t)+wn*t.*exp(-sig.*t);

figure(1) ;
 subplot(2,2,1);
 plot(t,x1);
title('b=0.02');
 subplot(2,2,2);
 plot(t,x2);
 title('b=0.2');
 subplot(2,2,3);
 plot(t,x3);
 title('b=0.5');
 subplot(2,2,4);
 plot(t,x4);
title('b=2');
print -deps hw3_prob51.eps;
 
m=1;
k=1;
wn=sqrt(k/m);
t=0:0.01:200;
b=2;
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x1=exp(-sig.*t)+wn*t.*exp(-sig.*t);

k=1;
b=2;
m=5;
wn=sqrt(k/m);
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x2=sig/wd.*exp(-sig.*t) .*sin(wd.*t)+exp(-sig.*t).*cos(wd.*t);

m=50;
wn=sqrt(k/m);
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x3=sig/wd.*exp(-sig.*t) .*sin(wd.*t)+exp(-sig.*t).*cos(wd.*t);

m=500;
wn=sqrt(k/m);
zeta=b/2/sqrt(k*m);
sig=wn*zeta;
wd=wn*sqrt(1-zeta^2);
x4=sig/wd.*exp(-sig.*t) .*sin(wd.*t)+exp(-sig.*t).*cos(wd.*t);

figure(2) ;
subplot(2,2,1);
plot(t,x1);
title('m=1');
subplot(2,2,2);
plot(t,x2);
title('m=5');
subplot(2,2,3);
plot(t,x3)
title('m=50');;
subplot(2,2,4);
plot(t,x4);
title('m=500');
print -deps hw3_prob52.eps;

    
clear all;

t=0:0.01:20;
wn=1;
zeta=1;
sig=wn;
x1=exp(-sig.*t)+wn*t.*exp(-sig.*t);
    
zeta=2;
s1=(-zeta*wn+sqrt(zeta^2-1))/2;
s2=(-zeta*wn-sqrt(zeta^2-1))/2;
x2=1/(s1-s2)*(-s2*exp(s1.*t)+s1*exp(s2.*t));

zeta=5;
s1=(-zeta*wn+sqrt(zeta^2-1))/2;
s2=(-zeta*wn-sqrt(zeta^2-1))/2;
x3=1/(s1-s2)*(-s2*exp(s1.*t)+s1*exp(s2.*t));
    
zeta=10;
s1=(-zeta*wn+sqrt(zeta^2-1))/2;
s2=(-zeta*wn-sqrt(zeta^2-1))/2;
x4=1/(s1-s2)*(-s2*exp(s1.*t)+s1*exp(s2.*t));

figure(3) ;
subplot(2,2,1);
plot(t,x1);
title('damping=1');
subplot(2,2,2);
plot(t,x2);
title('damping=2');
subplot(2,2,3);
plot(t,x3);
title('damping=5');
subplot(2,2,4);
plot(t,x4);
title('damping=10');

print -deps hw3_prob53.eps;
