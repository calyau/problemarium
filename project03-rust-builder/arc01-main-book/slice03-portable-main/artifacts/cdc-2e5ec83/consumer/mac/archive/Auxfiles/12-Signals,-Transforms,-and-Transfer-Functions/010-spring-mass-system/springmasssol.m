clear all; close all; %clears the workspace and closes all figures
t=[0:0.01:20]; %creates time vector
%Next line creates key constants
wd=1*sqrt(1-0.5^2); C=1/sqrt(1-0.5^2);
phi=atan2(sqrt(1-0.5^2),0.5);
X=[]; %Creates an empty matrix where I can store each value x(t)
for i=1:length(t) %starts a for loop index from 1 to the length of t
%If loop should be clear
if t(i)<2
    x=0;
elseif t(i)<10
    x=1-C*exp(-0.5*(t(i)-2))*sin(wd*(t(i)-2)+phi);
else
    x=1-C*exp(-0.5*(t(i)-2))*sin(wd*(t(i)-2)+phi)...
        -(1-C*exp(-0.5*(t(i)-10))*sin(wd*(t(i)-10)+phi));
end
X=[X,x]; %Adds new x(t_i) to matrix x(t)
end
plot(t,X)
