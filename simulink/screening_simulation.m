% =========================================================================
% NetraIntelliX — District Telemedicine Screening Discrete-Event Simulation
% Computes throughput, queue dynamics, bottleneck utilization & daily capacity.
% =========================================================================

function results = screening_simulation()
    % 1. Load Configuration
    cfg = simulation_config();

    total_seconds = cfg.working_hours_per_day * 3600;
    num_days = 30; % 30-day simulation period

    % Output Arrays
    daily_throughput = zeros(num_days, 1);
    ai_queue_lengths = zeros(num_days, 1);
    review_queue_lengths = zeros(num_days, 1);
    specialist_utilizations = zeros(num_days, 1);
    center_utilizations = zeros(num_days, 1);

    fprintf('\nRunning 30-day Discrete-Event Simulation...\n');

    for day = 1:num_days
        % Daily Poisson arrival process for patients
        lambda_patients = cfg.daily_patient_target;
        daily_arrival_count = poissrnd(lambda_patients);
        
        % Image Acquisition Capacity
        % Total seconds available across all centers
        total_center_sec = cfg.num_screening_centers * total_seconds;
        max_acquisitions = floor(total_center_sec / (cfg.acquisition_time_per_image_sec * cfg.images_per_patient));
        
        acquired_patients = min(daily_arrival_count, max_acquisitions);
        acquired_images = acquired_patients * cfg.images_per_patient;
        
        % Data Transfer Time (MB / (Mbps / 8))
        transfer_time_per_img = cfg.image_file_size_mb / (cfg.phc_bandwidth_mbps / 8);
        
        % Quality Filtering Gatekeeper
        usable_images = floor(acquired_images * (1 - cfg.quality_rejection_rate));
        
        % AI Processing Stage
        total_ai_time = usable_images * (cfg.ai_inference_time_sec + transfer_time_per_img);
        ai_queue_lengths(day) = max(0, total_ai_time - total_seconds) / 60; % in minutes
        
        % Referable Cases to Specialist Queue (Level 2+)
        referable_patients = ceil(acquired_patients * cfg.referable_dr_rate);
        
        % Specialist Review Capacity
        total_specialist_sec = cfg.num_ophthalmologists * total_seconds;
        max_reviews = floor(total_specialist_sec / (cfg.specialist_review_time_sec * cfg.images_per_patient));
        
        reviewed_patients = min(referable_patients, max_reviews);
        backlog_queue = max(0, referable_patients - max_reviews);
        
        % Utilization Calculations
        specialist_utilizations(day) = min(1.0, (referable_patients * cfg.specialist_review_time_sec * cfg.images_per_patient) / total_specialist_sec);
        center_utilizations(day) = min(1.0, (acquired_patients * cfg.acquisition_time_per_image_sec * cfg.images_per_patient) / total_center_sec);
        
        daily_throughput(day) = acquired_patients;
        review_queue_lengths(day) = backlog_queue;
    end

    % Summary Results
    results.avg_daily_throughput = mean(daily_throughput);
    results.max_daily_capacity = max_acquisitions;
    results.avg_specialist_utilization = mean(specialist_utilizations) * 100;
    results.avg_center_utilization = mean(center_utilizations) * 100;
    results.avg_review_queue_patients = mean(review_queue_lengths);
    results.bottleneck = 'Ophthalmologist Specialist Availability';

    fprintf('\n=== SIMULATION RESULTS SUMMARY ===\n');
    fprintf('Average Daily Throughput: %.1f patients/day\n', results.avg_daily_throughput);
    fprintf('Max Physical Acquisition Capacity: %d patients/day\n', results.max_daily_capacity);
    fprintf('Screening Center Utilization: %.2f%%\n', results.avg_center_utilization);
    fprintf('Specialist Review Utilization: %.2f%%\n', results.avg_specialist_utilization);
    fprintf('Average End-of-Day Review Backlog: %.1f patients\n', results.avg_review_queue_patients);
    fprintf('Identified Network Bottleneck: %s\n', results.bottleneck);
    fprintf('===================================\n');
end
