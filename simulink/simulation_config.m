% =========================================================================
% NetraIntelliX — District-Level Screening Simulation Configuration
% Smart India Hackathon (SIH 2026) Prototype Component
% =========================================================================

function config = simulation_config()
    % District Telemedicine Screening Parameters

    % Infrastructure Parameters
    config.num_screening_centers = 10;     % Rural PHCs / vision centers
    config.num_ophthalmologists = 2;       % District hospital specialists
    config.working_hours_per_day = 8;      % Operating hours

    % Patient Traffic Parameters
    config.annual_target_patients = 50000; % District target population
    config.working_days_per_year = 300;   % Annual operating days
    config.images_per_patient = 2;         % Left + Right eye fundus

    % Operational Timings (in seconds)
    config.acquisition_time_per_image_sec = 120; % 2 minutes positioning/capture
    config.image_file_size_mb = 3.5;              % Average compressed size
    config.phc_bandwidth_mbps = 5.0;              % Broadband connection speed
    config.ai_inference_time_sec = 0.85;          % NetraIntelliX PyTorch GPU time
    config.quality_rejection_rate = 0.08;         % 8% images ungradable -> recapture
    config.referable_dr_rate = 0.22;              % 22% cases flagged as Level 2+
    config.specialist_review_time_sec = 180;      % 3 mins specialist review

    % Compute Derived Daily Loads
    config.daily_patient_target = ceil(config.annual_target_patients / config.working_days_per_year);
    config.daily_images_target = config.daily_patient_target * config.images_per_patient;
    
    fprintf('=== NetraIntelliX Simulation Config Loaded ===\n');
    fprintf('Centers: %d | Ophthalmologists: %d\n', config.num_screening_centers, config.num_ophthalmologists);
    fprintf('Target Daily Patients: %d | Target Daily Images: %d\n', config.daily_patient_target, config.daily_images_target);
end
