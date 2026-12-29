# NetraIntelliX — MATLAB / Simulink Capacity Simulation

This directory contains the resource, queueing, and throughput simulation model for district-level diabetic retinopathy telemedicine screening.

## Files
- `simulation_config.m`: MATLAB script initializing district screening parameters.
- `screening_simulation.m`: Discrete-event simulation runner calculating daily throughput, specialist utilization, and queue backlog.
- `plot_simulation.m`: Plotting script generating visual charts.
- `simulink_model_spec.md`: Complete block diagram architectural specification for opening in Simulink / SimEvents.
- `sample_inputs.csv`: Configured input parameters dataset.
- `sample_outputs.csv`: 15-day simulated operational output dataset.

## How to Run in MATLAB
```matlab
% In MATLAB command window:
cd simulink
plot_simulation
```
