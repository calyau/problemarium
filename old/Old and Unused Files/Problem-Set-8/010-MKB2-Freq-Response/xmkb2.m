m1=25
b1=1
k1=100

m2=1
b2=1
k2=10^4

m_1=tf([m1 b1+b2 k1+k2],[1])
m_2=tf([m2 b2 k2],[1])
b_2=tf([b2 k2],[1])

H_1=m_2/(m_1*m_2-b_2*b_2)
figure(1)
bode(H_1)

H_2=b_2/(m_1*m_2-b_2*b_2)
figure(2)
bode(H_2)

ZPK_1=zpk(H_1)
ZPK_2=zpk(H_2)

[Z1,P1,K1]=zpkdata(ZPK_1,'v')
[Z2,P2,K2]=zpkdata(ZPK_2,'v')

figure(3)
hold on
plot(real(Z1),imag(Z1),'o')
plot(real(P1),imag(P1),'x')
xlabel('Real Axis')
ylabel('Imaginary Axis')
axis([-.6 0 -120 120])

hold off

figure(4)
hold on
plot(real(Z2),imag(Z2),'o')
plot(real(P2),imag(P2),'x')
xlabel('Real Axis')
ylabel('Imaginary Axis')
axis([-10250 250 -120 120])
hold off

figure(5)
step(H_1)

figure(6)
step(H_2)
