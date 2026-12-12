%diff3sol, a script for Problem Archive problem Differential Equations 3
figure(1)
plot(-100,0,'x')
axis([-150 50 -30 30])
figure(6)
t=[-.05:.001:.05];
y=exp(-100*t)+101*t.*exp(-100*t);
subplot(3,1,1)
plot(t,y)
title('d^2y/dt^2+200dy/dt+10000y=0 with dy/dt(0 s)=1 m/s and y(0 s)= 1 m')
xlabel('time (s)')
ylabel('position (m)')
t=[0:.001:.1];
y=exp(-100*t)+101*t.*exp(-100*t);
subplot(3,1,2)
plot(t,y)
xlabel('time (s)')
ylabel('position (m)')
t=[-.01:.0001:.01];
y=exp(-100*t)+101*t.*exp(-100*t);
subplot(3,1,3)
plot(t,y)
xlabel('time (s)')
ylabel('position (m)')
axis([-.002 .002 .999 1.001])