% spirograph
% DL Trumper 9/13/01     
% revised 9/17/01 to fix minus sign error in theta3

r0 = 2;
r2 = .84;
r3 = .7;

theta1 = [0:pi/1000:100*pi];
theta3 = -theta1*((r0/r2) - 1);

position = (r0-r2)*exp(j*theta1) + r3*exp(j*theta3);
figure(1)
plot(position)
axis equal