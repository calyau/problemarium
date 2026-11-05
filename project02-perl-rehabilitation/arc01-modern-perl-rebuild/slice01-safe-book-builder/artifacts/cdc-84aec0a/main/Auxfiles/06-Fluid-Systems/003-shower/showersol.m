%Shower Solution showersol.m
R= 1.5e9
L=7e6
P_0=3e5
tau=L/R
q_0=P_0/R
t=[0:.0001:.035];
q=q_0 * exp(-t/tau)

figure(1)
plot(t,q)
xlabel('time [s]')
ylabel('q_n [m^3/sec]')

figure(2)
xlabel('time [s]')
ylabel('P_n [Pa]')

line([0 0],[-1 5])
line([-.000 .030], [0 0])