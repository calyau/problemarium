%Larry Hawe
%lhawe2@mit.edu

M=1
K=100
B=1

H = tf([1],[M B K])

figure(1)
bode(H)