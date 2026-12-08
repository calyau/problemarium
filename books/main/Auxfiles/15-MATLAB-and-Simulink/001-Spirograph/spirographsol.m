% This MATLAB script plots a spirograph.
r0 = 2; % r0 is the outside (hole) radius
r2 = .84; % r2 is the inside gear radius
r3 = .7; % r3 is the radius at which the pen is
% held (wrt the gear center)

theta1 = [0:pi/1000:100*pi]; % theta1 defines an arbitrarily
% long list of angle positions which describes the path of
% the CENTER of the gear as it rotations in a ccw direction.
% Theta1 is long enough to 'ensure' the path will have been
% traced completely at least once.

theta3 = -theta1*((r0/r2) - 1); % theta3 defines the angle
% of a line from the gear center to the gear pen. The geometry
% forces theta3 to be proportional to theta1 over time, just
% as with any standard gear system. Note, however, that the
% ratio of angles is the ratio of the two radii
% (hole_radius/gear_radius) MINUS 1, because for each time the
% gear makes a complete circuit around the hole, the surface
% on which it has travelled has "looped in on itself". Also,
% theta3 will be in the opposite sense as theta1: hence the
% minus sign.(i.e. If the gear center is making a ccw circuit
% in the hole, it is rotating in a cw direction.)

position = (r0-r2)*exp(j*theta1) + r3*exp(j*theta3);
% position defines a vector of complex numbers describing
% the complete path of the pen as the sum of the paths of
% the center of the gear and of pen wrt the gear.

figure(1) % make figure 1 the current figure
plot(position) % plots the real vs. imag parts of position
axis equal % forces the same scaling in x and y dir's.