A=7;
B=2;
w=100;
t=[0:.0001:2*pi*3/100];
y=A*cos(w*t)+B*sin(w*t);
figure(1)
subplot(2,1,1)
plot(t,y)
title('Acos(wt)+Bsin(wt) where A=7 m, B=2 m, w=100 rad/sec')
xlabel('time (s)')
ylabel('position (m)')
subplot(2,1,2)
%or plotting ce^(jwt)+c*e^(-jwt) we have
c=A/2-B/2*j;
cstar=A/2+B/2*j;
y=c*exp(j*w*t)+cstar*exp(-j*w*t);
plot(t,y)
title('ce^{jwt}+c^*e^{jwt} where c=A/2-B/2j , c^*=A/2+B/2j, w=100 rad/s')
xlabel('time (s)')
ylabel('position (m)')
