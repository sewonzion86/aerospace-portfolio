%% animate_quad.m
% Animates the quadcopter using the QUAD_STATES array logged from Simulink.
% Columns of QUAD_STATES (in order): x, y, z, phi, theta, psi
%
% Run your Simulink model FIRST so QUAD_STATES exists in the workspace,
% then run this script.

clear states dt N t
if ~exist('QUAD_STATES','var')
    error('QUAD_STATES not found. Run the Simulink model first.');
end

states = QUAD_STATES;      % N x 6  [x y z phi theta psi]
N  = size(states,1);
dt = 0.01;                  % matches your To Workspace sample time
t  = (0:N-1)*dt;

% ---- drone geometry: simple X-frame, arm length for drawing only ----
armLen = 0.3;               % visual arm length (m) - independent of physics l
arms_body = [ armLen  0     0;
             -armLen  0     0;
              0       armLen 0;
              0      -armLen 0]';   % 3x4, one column per rotor tip

figure('Color','w');
ax = axes; hold(ax,'on'); grid(ax,'on'); axis(ax,'equal');
xlabel('X (m)'); ylabel('Y (m)'); zlabel('Z (m) [NED: negative = up]');
view(3);

% axis limits based on the full logged trajectory, with padding
pad = 1.0;
xlim([min(states(:,1))-pad, max(states(:,1))+pad]);
ylim([min(states(:,2))-pad, max(states(:,2))+pad]);
zlim([min(-states(:,3))-pad, max(-states(:,3))+pad]);   % flip z for plotting "up"

% trajectory trail
trailX = []; trailY = []; trailZ = [];
trailPlot = plot3(ax, nan, nan, nan, 'b-', 'LineWidth', 1);

% rotor markers + arm lines (initialize, update each frame)
armPlot = gobjects(4,1);
for k = 1:4
    armPlot(k) = plot3(ax, [0 0], [0 0], [0 0], '-o', ...
        'LineWidth', 2, 'MarkerSize', 6, 'MarkerFaceColor', 'r');
end
bodyDot = plot3(ax, 0,0,0, 'ks', 'MarkerSize', 8, 'MarkerFaceColor', 'k');
titleH = title(ax, '');

for i = 1:2:N   % step by 2 for playback speed; use 1:N for full detail
    x = states(i,1); y = states(i,2); z = states(i,3);
    phi = states(i,4); theta = states(i,5); psi = states(i,6);

    % rotation matrix body -> earth (ZYX)
    Rz = [cos(psi) -sin(psi) 0; sin(psi) cos(psi) 0; 0 0 1];
    Ry = [cos(theta) 0 sin(theta); 0 1 0; -sin(theta) 0 cos(theta)];
    Rx = [1 0 0; 0 cos(phi) -sin(phi); 0 sin(phi) cos(phi)];
    R = Rz*Ry*Rx;

    arms_earth = R*arms_body;    % 3x4, rotated arm tips (relative to body origin)

    centerE = [x; y; -z];        % flip z sign so "up" plots upward

    for k = 1:4
        tip = centerE + [arms_earth(1,k); arms_earth(2,k); -arms_earth(3,k)];
        set(armPlot(k), 'XData', [centerE(1) tip(1)], ...
                         'YData', [centerE(2) tip(2)], ...
                         'ZData', [centerE(3) tip(3)]);
    end
    set(bodyDot, 'XData', centerE(1), 'YData', centerE(2), 'ZData', centerE(3));

    trailX(end+1) = centerE(1); %#ok<SAGROW>
    trailY(end+1) = centerE(2); %#ok<SAGROW>
    trailZ(end+1) = centerE(3); %#ok<SAGROW>
    set(trailPlot, 'XData', trailX, 'YData', trailY, 'ZData', trailZ);

    set(titleH, 'String', sprintf('t = %.2f s   |   \\phi=%.2f  \\theta=%.2f  \\psi=%.2f rad', ...
        t(i), phi, theta, psi));

    drawnow;
end

