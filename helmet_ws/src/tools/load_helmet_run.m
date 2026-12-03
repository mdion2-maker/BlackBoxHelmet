function run = load_helmet_run(folder)
%LOAD_HELMET_RUN Load a simulated helmet run exported by `ros2 run helmet_sim generate --csv`.
%   run = load_helmet_run('data/motorcycle_crash_s3') returns a struct with one table per topic
%   (run.imu_data_raw, run.imu_high_g, run.imu_mag, run.fsr_array, run.ground_truth_state, ...)
%   plus run.labels (struct array from labels.json) and run.scenario.
%
%   Units: accel m/s^2 (specific force, gravity included), gyro rad/s, mag T, FSR N.
%   Frames: head = x forward, y left, z up; world = ENU. Column t = absolute time (s),
%   t_rel = seconds from the start of the run.
%
%   Example:
%     run = load_helmet_run('data/single_high_s2');
%     a = run.imu_high_g;  amag = vecnorm([a.linear_acceleration_x a.linear_acceleration_y a.linear_acceleration_z], 2, 2) / 9.80665;
%     plot(a.t_rel, amag); xlabel('t (s)'); ylabel('|a| (g)');
%     L = run.labels(1); fprintf('%s at %.3f s: %.0f g, HIC15 %.0f\n', L.kind, L.t_onset, L.peak_linear_accel_g, L.hic15);

csvdir = fullfile(folder, 'csv');
files = dir(fullfile(csvdir, '*.csv'));
run = struct();
for k = 1:numel(files)
    name = erase(files(k).name, '.csv');
    opts = detectImportOptions(fullfile(csvdir, files(k).name), 'VariableNamingRule', 'modify');
    run.(matlab.lang.makeValidName(name)) = readtable(fullfile(csvdir, files(k).name), opts);
end
lab = jsondecode(fileread(fullfile(folder, 'labels.json')));
run.labels = lab.labels;
run.time_offset = lab.time_offset;
run.scenario = jsondecode(fileread(fullfile(folder, 'scenario.json')));
end
