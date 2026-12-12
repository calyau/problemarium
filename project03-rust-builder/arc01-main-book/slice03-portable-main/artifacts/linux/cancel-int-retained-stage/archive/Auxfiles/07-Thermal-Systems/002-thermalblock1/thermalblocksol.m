%The Hot Copper Block  thermalblocksol.m
%Part C
clear all
close all

cB=.1*385
cW=1 * 4200
rbw=.1
rwa=17
twinit = 25
twdiff = 1/6
m=rbw*cB*rwa*cW
c = rbw*cB + rwa*cB + rwa * cW
k=1

tw=[m c k]
s = roots(tw)
B = twdiff/(s(2)-s(1))
A= -B
C= twinit

figure(1)
plot(s ,0 , 'x')
axis([-.3 .05 -.25 .25])
xlabel('Real Part')
ylabel('Imaginary Part')
title('S-plane plot of poles for part (c)')


%Part D
figure(2)
subplot(2,1,1)
t1=[0:.001:40];    
T_w1 = A*exp(s(1)*t1) + B*exp(s(2)*t1) + C;
plot(t1,T_w1)
axis([0 40 25 25.7])
xlabel('Time, [s]')
ylabel('T_w(t) [^\circC]')
title('Plot of T_w(t), short time scale')

subplot(2,1,2)
t2=[0:5:500000];    
T_w2 = A*exp(s(1)*t2) + B*exp(s(2)*t2) + C;
plot(t2/3600,T_w2)
axis([0 120 25 25.7])
xlabel('Time, [hrs]')
ylabel('T_w(t) [^\circC]')
title('Plot of T_w(t), long time scale')


%Part E
twdiff2 = 1/12
B2 = twdiff2/(s(2)-s(1))
A2 = -B2
T_w3 = A2*exp(s(1)*t1) + B2*exp(s(2)*t1) + C;
T_w4 = A2*exp(s(1)*t2) + B2*exp(s(2)*t2) + C;

figure(3)
subplot(2,1,1)
plot(t1,T_w1,':')
hold
plot(t1,T_w3)
axis([0 40 25 25.7])
xlabel('Time, [s]')
ylabel('T_w(t) [^\circC]')
title('Plot of T_w(t), short time scale')

subplot(2,1,2)
plot(t2/3600,T_w2,':')
hold
plot(t2/3600,T_w4)
axis([0 120 25 25.7])
xlabel('Time, [hrs]')
ylabel('T_w(t) [^\circC]')
title('Plot of T_w(t), long time scale')