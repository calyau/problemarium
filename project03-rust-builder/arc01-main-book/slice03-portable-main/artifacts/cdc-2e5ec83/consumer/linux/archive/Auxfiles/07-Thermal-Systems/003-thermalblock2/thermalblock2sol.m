%The Hot Copper Block 2  thermalblock2sol.m
clear all
close all

cB=.1*385
cW=1 * 4200
rbw=.1
rwa=17
twinit = 25
twdiff = 0
m=rbw*cB*rwa*cW
c = rbw*cB + rwa*cB + rwa * cW
k=1

tw=[m c k]
s = roots(tw)
B = (68*s(1))/(s(2)-s(1))
A = -B-68
C = 93

figure(1)
subplot(2,1,1)
t1=[0:.001:20];    
T_w1 = A*exp(s(1)*t1) + B*exp(s(2)*t1) + C;
plot(t1,T_w1)
%axis([0 40 25 25.7])
xlabel('Time, [s]')
ylabel('T_w(t) [^\circC]')
title('Plot of T_w(t), short time scale')

subplot(2,1,2)
t2=[0:5:500000];    
T_w2 = A*exp(s(1)*t2) + B*exp(s(2)*t2) + C;
plot(t2/3600,T_w2)
axis([0 120 25 95])
xlabel('Time, [hrs]')
ylabel('T_w(t) [^\circC]')
title('Plot of T_w(t), long time scale')

