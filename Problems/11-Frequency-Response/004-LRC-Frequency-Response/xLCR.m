%Larry Hawe
%lhawe2@mit.edu

%Part (b)

L=5e-3
C=.02e-6
R=2.5e3

H = tf([L 0],[L*C L/R 1])
a=1/(2*R*C)
b=sqrt(1/(L*C) -1/(4*R^2*C^2))
c=1/(C*b)
t=[0:6e-4/5000:6e-4];
v_c=c*exp(-t*a).*sin(b*t);
figure(1)
step(H)
axis([0 6e-4 -500 500])
figure(2)
plot(t,v_c)
axis([0 6e-4 -500 500])
xlabel('time [s]')
ylabel('v_c(t) [V]')
figure(3)
bode(H)