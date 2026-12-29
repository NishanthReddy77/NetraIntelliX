# NetraIntelliX — Simulink Model Architecture Specification

## Overview
This document specifies the discrete-event model architecture for opening and executing the district-level telemedicine capacity simulation in **MathWorks Simulink** using **SimEvents / Simscape**.

---

## Block Diagram Architecture

```
[ Patient Generator ] (Poisson Arrival)
        │
        ▼
[ Vision Center Acquisition Queue ] ──► [ Camera Acquisition Server (N=10) ]
                                                        │
                                                        ▼
                                       [ Data Upload Subsystem (5 Mbps) ]
                                                        │
                                                        ▼
                                       [ NetraIntelliX Quality Gatekeeper ]
                                           /                       \
                                (Ungradable 8%)                 (Gradeable 92%)
                                       /                             \
                       [ Recapture Queue ]             [ GPU AI Screening Subsystem ]
                                                                      │
                                                        (DR Classification & Grad-CAM)
                                                                      │
                                                                      ▼
                                                       [ Referable Filter (Level 2+) ]
                                                           /                     \
                                                  (Non-Referable)           (Referable 22%)
                                                         /                        \
                                             [ Completed Cases ]   [ Specialist Review Queue ]
                                                                                  │
                                                                                  ▼
                                                                 [ Ophthalmologist Server (N=2) ]
                                                                                  │
                                                                                  ▼
                                                                     [ Final Signed Screening ]
```

---

## Block Specifications

### 1. Patient Generator Block
- **Type**: `Entity Generator` (SimEvents)
- **Generation Criterion**: Time-based Poisson arrival process ($\lambda = 167$ patients / day)
- **Entity Attributes**: `PatientID`, `EyeCount = 2`, `ArrivalTime`

### 2. Camera Acquisition Server Block
- **Type**: `Single Server / Parallel Server` (N = 10 Vision Centers)
- **Service Time**: Normal Distribution ($\mu = 120$ sec, $\sigma = 15$ sec per eye)
- **Queue Type**: FIFO Queue (Capacity = 20 patients per center)

### 3. Data Transfer Subsystem Block
- **Type**: `Delay Block`
- **Delay Formula**: $\text{Delay} = \frac{\text{File Size (MB)}}{\text{Bandwidth (Mbps)} / 8} = \frac{3.5}{0.625} = 5.6\text{ sec / image}$

### 4. Quality Gatekeeper Switch Block
- **Type**: `Output Switch / Probabilistic Router`
- **Routing Probabilities**:
  - Port 1 (Gradeable): 0.92
  - Port 2 (Ungradable / Recapture): 0.08

### 5. NetraIntelliX GPU AI Screening Subsystem
- **Type**: `Server` (GPU Batch Processing)
- **Service Time**: Constant ($0.85\text{ sec / image}$)

### 6. Referable Filter Block
- **Type**: `Output Switch`
- **Routing Probabilities**:
  - Non-Referable (Level 0–1): 0.78 -> Direct Discharge
  - Referable (Level 2–4): 0.22 -> Specialist Review Queue

### 7. Specialist Review Server Block
- **Type**: `Parallel Server` (N = 2 Ophthalmologists)
- **Service Time**: Triangular Distribution ($\text{Min} = 120\text{s}$, $\text{Mode} = 180\text{s}$, $\text{Max} = 300\text{s}$)

---

## Instructions to Open in MATLAB
1. Open MATLAB.
2. Navigate to the `simulink/` folder.
3. Run `simulation_config.m` to load workspace parameters.
4. Run `screening_simulation.m` to execute the simulation.
5. Run `plot_simulation.m` to display performance graphs and export `simulation_results.png`.
