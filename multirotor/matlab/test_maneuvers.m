%% test_maneuvers.m
% Programmatically sets the Step block values in your quad model and runs
% a chosen test maneuver, entirely from code - no Signal Builder needed.
%
% Requires: model open (drone_roll_hover_pitch), block names exactly
% "alt_cmd", "roll_cmd", "pitch_cmd", "yaw_cmd" (rename in Simulink if
% yours differ, or edit the strings below to match).

mdl = 'drone_roll_hover_pitch';   % <-- change if your model file is named differently

if ~bdIsLoaded(mdl)
    open_system(mdl);
end

%% ---- Choose ONE maneuver by uncommenting it, then run this script ----

% --- Maneuver 1: Roll right ---
set_param([mdl '/alt_cmd'],   'StepTime', '0', 'InitialValue', '0', 'FinalValue', '1');
set_param([mdl '/roll_cmd'],  'StepTime', '2', 'InitialValue', '0', 'FinalValue', '0.15');   % roll right at t=2
set_param([mdl '/pitch_cmd'], 'StepTime', '0', 'InitialValue', '0', 'FinalValue', '0');
set_param([mdl '/yaw_cmd'],   'StepTime', '0', 'InitialValue', '0', 'FinalValue', '0');

% --- Maneuver 2: Pitch forward then hold (uncomment to use instead) ---
% set_param([mdl '/alt_cmd'],   'StepTime', '0', 'InitialValue', '0', 'FinalValue', '1');
% set_param([mdl '/roll_cmd'],  'StepTime', '0', 'InitialValue', '0', 'FinalValue', '0');
% set_param([mdl '/pitch_cmd'], 'StepTime', '2', 'InitialValue', '0', 'FinalValue', '0.15');  % pitch forward
% set_param([mdl '/yaw_cmd'],   'StepTime', '0', 'InitialValue', '0', 'FinalValue', '0');

% --- Maneuver 3: Yaw spin test (uncomment to use instead) ---
% set_param([mdl '/alt_cmd'],   'StepTime', '0', 'InitialValue', '0', 'FinalValue', '1');
% set_param([mdl '/roll_cmd'],  'StepTime', '0', 'InitialValue', '0', 'FinalValue', '0');
% set_param([mdl '/pitch_cmd'], 'StepTime', '0', 'InitialValue', '0', 'FinalValue', '0');
% set_param([mdl '/yaw_cmd'],   'StepTime', '2', 'InitialValue', '0', 'FinalValue', '0.3');   % yaw 0.3 rad

%% ---- Run the simulation ----
simOut = sim(mdl, 'StopTime', '10');

% If your model uses "Single simulation output" (bundled 'out'), pull it out:
if evalin('base','exist(''QUAD_STATES'',''var'')')
    disp('QUAD_STATES already in base workspace - ready for animate_quad.m');
else
    QUAD_STATES = simOut.get('QUAD_STATES'); %#ok<NASGU>
    assignin('base','QUAD_STATES', QUAD_STATES);
    disp('Pulled QUAD_STATES from sim output into base workspace.');
end

disp('Done. Now run animate_quad to view this maneuver.');

