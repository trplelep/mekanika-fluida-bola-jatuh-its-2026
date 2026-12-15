%% buat_simulink_fluida.m
% Pembangkit Model Validasi MATLAB/Simulink (ode45) — Topik 2B: Bola Jatuh di Oli SAE 30
% Korelasi White diekspansi aljabar (bebas 0/0 saat v=0):
%   m * dv/dt = (rho_b - rho_f)*V*g - [6*pi*eta*r*v + 3*rho_f*A*v^2/(1+sqrt(Re)) + 0.2*rho_f*A*v^2]
% Kelompok: Mukhamad Miftahur Rizqi Kurniawan (2042261003) & Achmad Farel (2042261136)
% Departemen Teknik Instrumentasi, Fakultas Vokasi ITS, 2026

function buat_simulink_fluida()
    base_dir = fileparts(mfilename('fullpath'));
    if isempty(base_dir), base_dir = pwd; end
    data_dir = fullfile(base_dir, 'data');
    fig_dir  = fullfile(base_dir, 'latex', 'figures');
    if ~exist(data_dir, 'dir'), mkdir(data_dir); end
    if ~exist(fig_dir,  'dir'), mkdir(fig_dir);  end

    % Parameter acuan bola baja r = 3 mm pada Oli SAE 30 (20 C)
    g     = 9.81;
    r     = 3.0e-3;
    rho_b = 7850.0;
    rho_f = 890.0;
    eta   = 0.290;
    V     = (4/3) * pi * r^3;
    A     = pi * r^2;
    m     = rho_b * V;

    F_eff    = (rho_b - rho_f) * V * g;
    K_stokes = 6 * pi * eta * r;
    K_trans  = 3 * rho_f * A;
    K_newton = 0.2 * rho_f * A;
    K_Re     = (2 * rho_f * r) / eta;

    mdl = 'model_fluida_oli_white';
    if bdIsLoaded(mdl), close_system(mdl, 0); end
    slx_path = fullfile(base_dir, [mdl '.slx']);
    if exist(slx_path, 'file'), delete(slx_path); end

    new_system(mdl);
    load_system(mdl);

    set_param(mdl, ...
        'Solver', 'ode45', ...
        'StopTime', '0.30', ...
        'RelTol', '1e-9', ...
        'AbsTol', '1e-11', ...
        'MaxStep', '0.002');

    % Blok sistem
    add_block('simulink/Sources/Constant', [mdl '/Gaya_Berat_Efektif'], ...
        'Value', sprintf('%.10g', F_eff), 'Position', [260 30 330 60]);

    add_block('simulink/Math Operations/Gain', [mdl '/Drag_Stokes'], ...
        'Gain', sprintf('%.10g', K_stokes), 'Position', [150 105 220 135]);

    add_block('simulink/Math Operations/Math Function', [mdl '/v_Kuadrat'], ...
        'Operator', 'square', 'Position', [60 185 105 215]);

    add_block('simulink/Math Operations/Gain', [mdl '/K2_Transisi'], ...
        'Gain', sprintf('%.10g', K_trans), 'Position', [150 165 220 195]);

    add_block('simulink/Math Operations/Gain', [mdl '/Drag_Newton'], ...
        'Gain', sprintf('%.10g', K_newton), 'Position', [150 220 220 250]);

    add_block('simulink/Math Operations/Gain', [mdl '/Hitung_Re'], ...
        'Gain', sprintf('%.10g', K_Re), 'Position', [60 280 120 310]);

    add_block('simulink/Math Operations/Sqrt', [mdl '/Akar_Re'], ...
        'Position', [155 280 195 310]);

    add_block('simulink/Sources/Constant', [mdl '/Konstanta_1'], ...
        'Value', '1', 'Position', [155 335 195 360]);

    add_block('simulink/Math Operations/Sum', [mdl '/Penyebut_Transisi'], ...
        'Inputs', '++', 'Position', [235 285 265 335]);

    add_block('simulink/Math Operations/Divide', [mdl '/Drag_Transisi'], ...
        'Inputs', '*/', 'Position', [295 170 330 215]);

    add_block('simulink/Math Operations/Sum', [mdl '/Resultan_Gaya'], ...
        'Inputs', '+---', 'Position', [390 90 425 180]);

    add_block('simulink/Math Operations/Gain', [mdl '/Inv_Massa'], ...
        'Gain', sprintf('%.10g', 1/m), 'Position', [470 115 545 155]);

    add_block('simulink/Continuous/Integrator', [mdl '/Integrator_v'], ...
        'InitialCondition', '0', ...
        'LimitOutput', 'on', ...
        'LowerSaturationLimit', '0', ...
        'UpperSaturationLimit', 'inf', ...
        'Position', [590 117 630 153]);

    add_block('simulink/Sinks/Scope', [mdl '/Scope_v'], ...
        'Position', [705 55 745 90]);

    add_block('simulink/Sinks/To Workspace', [mdl '/Simpan_v'], ...
        'VariableName', 'sim_v_oli', ...
        'SaveFormat', 'Array', ...
        'Position', [690 120 775 150]);

    % Koneksi
    add_line(mdl, 'Gaya_Berat_Efektif/1', 'Resultan_Gaya/1',     'autorouting', 'on');
    add_line(mdl, 'Drag_Stokes/1',        'Resultan_Gaya/2',     'autorouting', 'on');
    add_line(mdl, 'v_Kuadrat/1',          'K2_Transisi/1',       'autorouting', 'on');
    add_line(mdl, 'v_Kuadrat/1',          'Drag_Newton/1',       'autorouting', 'on');
    add_line(mdl, 'K2_Transisi/1',        'Drag_Transisi/1',     'autorouting', 'on');
    add_line(mdl, 'Hitung_Re/1',          'Akar_Re/1',           'autorouting', 'on');
    add_line(mdl, 'Akar_Re/1',            'Penyebut_Transisi/1', 'autorouting', 'on');
    add_line(mdl, 'Konstanta_1/1',        'Penyebut_Transisi/2', 'autorouting', 'on');
    add_line(mdl, 'Penyebut_Transisi/1',  'Drag_Transisi/2',     'autorouting', 'on');
    add_line(mdl, 'Drag_Transisi/1',      'Resultan_Gaya/3',     'autorouting', 'on');
    add_line(mdl, 'Drag_Newton/1',        'Resultan_Gaya/4',     'autorouting', 'on');
    add_line(mdl, 'Resultan_Gaya/1',      'Inv_Massa/1',         'autorouting', 'on');
    add_line(mdl, 'Inv_Massa/1',          'Integrator_v/1',      'autorouting', 'on');
    add_line(mdl, 'Integrator_v/1',       'Scope_v/1',           'autorouting', 'on');
    add_line(mdl, 'Integrator_v/1',       'Simpan_v/1',          'autorouting', 'on');
    add_line(mdl, 'Integrator_v/1',       'Drag_Stokes/1',       'autorouting', 'on');
    add_line(mdl, 'Integrator_v/1',       'v_Kuadrat/1',         'autorouting', 'on');
    add_line(mdl, 'Integrator_v/1',       'Hitung_Re/1',         'autorouting', 'on');

    save_system(mdl, slx_path);

    % Ekspor diagram blok Simulink resolusi tinggi
    png_path = fullfile(fig_dir, 'simulink_fluida.png');
    print(['-s' mdl], '-dpng', '-r300', png_path);

    % Jalankan simulasi ode45
    simOut = sim(mdl, 'ReturnWorkspaceOutputs', 'on');
    t_sim = simOut.tout;
    v_sim = simOut.sim_v_oli;

    % Simpan titik sampel bersih (interval 0.015 s) untuk overlay Gnuplot
    t_grid = (0:0.015:0.30)';
    v_grid = interp1(t_sim, v_sim, t_grid, 'pchip');
    v_grid(v_grid < 0) = 0;

    dat_path = fullfile(data_dir, 'fluida_simulink_ode45.dat');
    fid = fopen(dat_path, 'w');
    fprintf(fid, '# Validasi Silang MATLAB/Simulink (ode45) — Bola Baja r=3mm di Oli SAE 30 (White)\n');
    fprintf(fid, '# v_t Simulink (t=0.30s): %.6f m/s\n', v_grid(end));
    fprintf(fid, '# t(s)  v_simulink_oli(m/s)\n');
    for idx = 1:numel(t_grid)
        fprintf(fid, '%8.4f %14.6f\n', t_grid(idx), v_grid(idx));
    end
    fclose(fid);

    fprintf('[SIMULINK FLUIDA OK] SLX=%s | PNG=%s | vt(0.30s)=%.6f m/s\n', slx_path, png_path, v_grid(end));
    close_system(mdl, 0);
end
