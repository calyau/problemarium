clear all; close all;
num=[1 110 1100 1000]; den=[1 2 52 51 50];
A=roots(num); Ar=real(A);Ai=imag(A);
B=roots(den);Br=real(B);Bi=imag(B);
plot(Ar,Ai,'o',Br,Bi,'x')

grid on;
figure(2)
step(tf(num,den))