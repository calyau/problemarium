clc;
clear all;
close all;
m=500;
k=5e4;
c=2e3;
wn=sqrt(k/m)
z=c/2/sqrt(k*m)
wd=wn*sqrt(1-z^2)
sig=z*wn
A= c/m/wd - z*wn/wd
