%Transistor Solution transistorsol.m
rdc=.1
rcd=.2
rsa=.5
cs=450

tau=rsa*cs

t1=[0:.001:1];
t2=[1:.5:1000];
gen_t1 = -225*exp(-t1/tau);
ts1=gen_t1 + 275;
tc1=gen_t1+375;
td1=gen_t1+425;

gen_t2 = exp(-t2/tau);
ts2=gen_t2 + 50;
tc2=gen_t2+60;
td2=gen_t2+65;

figure(1)
subplot(3,2,1)
plot(t1,td1)
xlabel('time [s]')
ylabel('T_d(t) [^\circ C]')
subplot(3,2,3)
plot(t1,tc1)
xlabel('time [s]')
ylabel('T_c(t) [^\circ C]')
subplot(3,2,5)
plot(t1,ts1)
xlabel('time [s]')
ylabel('T_s(t) [^\circ C]')
subplot(3,2,2)
plot(t2,td2)
xlabel('time [s]')
ylabel('T_d(t) [^\circ C]')
subplot(3,2,4)
plot(t2,tc2)
xlabel('time [s]')
ylabel('T_c(t) [^\circ C]')
subplot(3,2,6)
plot(t2,ts2)
xlabel('time [s]')
ylabel('T_s(t) [^\circ C]')