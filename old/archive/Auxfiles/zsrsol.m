%Justin Verdirame

%%--Rotary System
J=0.1;
C1=1E-3;
C2=3E-3;

num_rot=[1];
den_rot=[J C1+C2 0];

sys_rot=tf(num_rot, den_rot);
step(sys_rot);

%%--Translational System
M=10;
K1=10^5;
K2=8E5;
C1=300;
C2=C1;

num_trans=[1e3];
den_trans=[M C1+C2 K1+K2];

t=0:0.0001:0.2;
figure(2)
sys_trans=tf(num_trans,den_trans);
step(sys_trans,t);




