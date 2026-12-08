clear all;
close all;
t=0:0.1:10;
vm=t;
xm=max(t.^2/2,0);
vk=0;
xk=ones(1,length(t));
vc=1;
xc=vm;
figure(1);
subplot(6,1,1);
plot(t,vm);
title('velocity of mass');
axis([-1 10 0 10])
subplot(6,1,2);
plot(t,xm);
title('position of mass');
axis([-1 10 0 50])
subplot(6,1,3);
hold on;
plot(t,vk);
plot([0 0],[0,1]);
axis([-1 10 0 2])
title('velocity of spring');
subplot(6,1,4);
hold on;
plot(t,xk);
plot([0 0],[0,1]);
title('position of spring');
axis([-1 10 0 2])
subplot(6,1,5);
hold on;
plot(t,xk);
plot([0 0],[0,1]);
title('velocity of dashpot');
axis([-1 10 0 2])
subplot(6,1,6);
plot(t,xc);
title('position of dashpot');
axis([-1 10 0 10])
