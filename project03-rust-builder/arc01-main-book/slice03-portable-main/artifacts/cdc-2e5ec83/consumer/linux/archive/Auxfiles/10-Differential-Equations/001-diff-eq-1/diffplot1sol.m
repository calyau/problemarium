t=[-4:.01:1];
y=10*exp(-6)*exp(-2*t);
figure(2)
plot(t,y)
title('500dy/dt+1000y=0 with y(-3 s)=10 m')
xlabel('time (s)')
ylabel('position (m)')
