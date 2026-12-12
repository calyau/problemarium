clear all; close all;
A1=[1 10 35 50 24];
A2=[1 8 42 85 50];
A3=[1 7 135 550 2500];
S1=tf(1,A1); S2=tf(1,A2); S3=tf(1,A3);
%stuff to make plots
%Case I
t=[0:0.01:10];
x1=exp(-4*t);x2=exp(-3*t);x3=exp(-2*t);x4=exp(-t);
figure(1)
subplot(1,2,1)
plot(t,x1,t,x2,t,x3,t,x4)
title('Individual components of x(t)')
xlabel('Time (s)')
axis square;
subplot(1,2,2)
plot(t,x1+x2+x3+x4)
title('Total Response x(t)')
xlabel('Time (s)')
axis square;
omegan=1;
t=[0:0.01:20];
xt=(t-sin(omegan*t)/omegan)/omegan^2;
figure(4)
plot(t,xt)
