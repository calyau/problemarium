% Sketch of x(t)=(e^-t - e^-1)*(u_s(t)-u_s(t-1))

t=0:0.001:2;
u=ones(length(t),1);
u_1=[zeros(1000,1); ones(1001,1);];
for i=1:2001
    x(i)=(exp(-t(i)) - exp(-1))*(u(i) - u_1(i));
end

plot(t,x,'.')
xlabel('time(sec)')
ylabel('x(t)')
