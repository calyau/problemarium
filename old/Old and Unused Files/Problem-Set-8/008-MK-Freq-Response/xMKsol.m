%Larry Hawe
%lhawe2@mit.edu

M=1
K=100
B=1e-8
H = tf([1],[M B K])

figure(1)
bode(H)