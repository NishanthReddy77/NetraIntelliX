% =========================================================================
% NetraIntelliX — Plot Simulation Outputs
% Generates visualization plots for throughput, queue length, and utilization.
% =========================================================================

function plot_simulation()
    res = screening_simulation();

    figure('Name', 'NetraIntelliX District Telemedicine Simulation', 'Position', [100 100 900 600]);

    % Subplot 1: Daily Throughput
    subplot(2, 2, 1);
    bar(1:30, res.daily_throughput, 'FaceColor', [0.01 0.52 0.78]);
    title('Daily Patient Throughput');
    xlabel('Day'); ylabel('Patients Screened');
    grid on;

    % Subplot 2: Specialist Utilization
    subplot(2, 2, 2);
    plot(1:30, res.specialist_utilizations * 100, '-o', 'LineWidth', 2, 'Color', [0.85 0.33 0.1]);
    title('Specialist Workload Utilization (%)');
    xlabel('Day'); ylabel('Utilization (%)');
    ylim([0 110]);
    grid on;

    % Subplot 3: Review Queue Backlog
    subplot(2, 2, 3);
    plot(1:30, res.review_queue_lengths, '-s', 'LineWidth', 2, 'Color', [0.49 0.18 0.56]);
    title('End-of-Day Review Queue Backlog');
    xlabel('Day'); ylabel('Patients Pending');
    grid on;

    % Subplot 4: Bottleneck Summary Card
    subplot(2, 2, 4);
    axis off;
    text(0.1, 0.8, 'NetraIntelliX Simulation Summary', 'FontSize', 14, 'FontWeight', 'bold');
    text(0.1, 0.6, sprintf('Avg Throughput: %.1f patients/day', res.avg_daily_throughput), 'FontSize', 12);
    text(0.1, 0.45, sprintf('Specialist Load: %.1f%%', res.avg_specialist_utilization), 'FontSize', 12);
    text(0.1, 0.3, sprintf('Primary Bottleneck:\n%s', res.bottleneck), 'FontSize', 11, 'Color', 'red', 'FontWeight', 'bold');

    saveas(gcf, 'simulation_results.png');
    fprintf('Simulation plots saved to simulation_results.png\n');
end
