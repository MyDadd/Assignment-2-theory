# Warehouse Sorting Robot

**Course:** Introduction to Artificial Intelligence  
**Option:** A — Automated Warehouse Sorting Robot  
**Lab Track:** Option B (Assigned Application)

A grid-based Python simulation of an autonomous warehouse sorting robot. The robot perceives its environment, plans optimal paths using A\*, and delivers packages to labeled destination bins. This project is the practical implementation of the PEAS specification defined below.

---

## Running the Simulation

```bash
# Install dependencies
pip install -r requirements.txt

# Run with live visualization (default: 8 packages)
python main.py

# Custom number of packages
python main.py --packages 12

# Terminal output only (no matplotlib window)
python main.py --no-viz
```

---

## Project Structure

```
warehouse-sorting-robot/
├── main.py                  ← Entry point, runs the full simulation
├── requirements.txt
├── environment/
│   ├── warehouse.py         ← Grid layout, bin positions, package spawner
│   └── package.py           ← Package class with label and destination
├── agent/
│   ├── robot.py             ← Robot agent: sensors, actuators, delivery logic
│   └── pathfinder.py        ← A* pathfinding algorithm
└── metrics/
    └── tracker.py           ← Performance measure logging and report
```

---

## Task 1: PEAS Specification

### System Overview

The agent under analysis is an **Automated Warehouse Sorting Robot** operating inside a structured grid-based warehouse floor. It receives packages at an input conveyor, reads their category label, navigates to the correct destination bin, and returns for the next package — continuously, without human intervention.

---

### Performance Measures

1. **Packages Sorted Correctly Per Run:** The primary success metric — how many packages reached their intended destination bin out of the total processed.
2. **Average Steps Per Delivery:** Measures path efficiency. A well-planned route via A\* should minimize steps compared to a naive traversal.
3. **False Placement Rate:** The fraction of packages dropped at an incorrect bin. In a deterministic environment this should be zero; any non-zero value indicates a logic fault.
4. **Total Simulation Time (ms):** End-to-end wall-clock time for processing the full package queue, reflecting real-time throughput.

---

### Environment

The robot operates within a **discrete, grid-based warehouse floor** consisting of 10 × 11 cells. The layout includes horizontal shelf rows that act as physical obstacles, four labeled destination bins fixed at the far end of the warehouse, and a conveyor input zone at the top-left corner where packages arrive. The environment is fully known to the robot before operation begins — no dynamic obstacles or layout changes occur during a run.

---

### Actuators

- **Movement Engine:** Moves the robot one cell at a time in four directions — North, South, East, West — along walkable floor cells.
- **Pick-Up Mechanism:** Lifts a package from the conveyor input when the robot is positioned at that cell.
- **Drop Mechanism:** Deposits the held package at the robot's current position, completing a delivery when at the correct bin.

---

### Sensors

- **Position Sensor:** Returns the robot's current (row, col) coordinates on the grid at all times.
- **Adjacent Cell Scanner:** Reads the contents of the four neighboring cells (floor, shelf, or bin) to support collision-aware planning.
- **Package Label Reader:** Identifies the category label (A, B, C, or D) of the package currently held by the robot.
- **Bin Location Map:** A pre-loaded internal map of all destination bin coordinates, used by the pathfinder to compute routes.

---

## Task 2: Environment Classification

| Dimension | Classification | Justification |
|---|---|---|
| Fully Observable vs. Partially Observable | **Fully Observable** | The robot has complete access to the entire warehouse grid, all shelf and bin positions, and the package destination map before the simulation begins. No information is hidden. |
| Single-agent vs. Multi-agent | **Single-agent** | One robot operates in the warehouse. There are no competing agents, no other robots, and no entities that act independently within the environment. |
| Deterministic vs. Stochastic | **Deterministic** | Given the same starting position and package label, A\* always produces the same optimal path. The environment does not introduce randomness into outcomes. |
| Episodic vs. Sequential | **Sequential** | The robot's physical position after completing one delivery becomes the starting point for the next. Prior actions directly affect the cost and route of future deliveries. |
| Static vs. Dynamic | **Static** | The warehouse grid, shelf layout, and bin positions do not change while the robot is planning or executing a move. The environment waits for the agent. |
| Discrete vs. Continuous | **Discrete** | The grid uses integer cell coordinates, movement is one cell per step, and package labels are categorical (A, B, C, D). There are no continuous-valued state variables. |

---

## Task 3: Critical Analysis

### 3.1 — Greatest Technical Challenge

In this specific implementation, the environment is deliberately kept simple — fully observable, deterministic, static, and discrete. This makes **sequential decision-making** the most interesting dimension from an engineering perspective. Because the robot does not return to a fixed home position between deliveries (it starts the next trip from wherever the last drop ended), path costs are not uniform across deliveries. A robot that just finished a Bin D delivery starts much farther from Bin A than one that just completed a Bin A delivery.

Scaling this up to a real warehouse with dozens of robots and dynamically arriving packages would require solving a form of the **Vehicle Routing Problem** — an NP-hard combinatorial optimization problem. The sequential nature of the task means greedy next-best decisions can compound into globally inefficient routes. This is the dimension that would force a shift from simple A\* to reinforcement learning or multi-agent coordination algorithms in production.

### 3.2 — Utility Function and Trade-off Analysis

The central trade-off in a warehouse robot is between **delivery speed and placement accuracy**. A robot rushing through the warehouse at maximum speed with no error checking might misread a package label or drop a package one cell short of the bin. A slower, more deliberate robot achieves higher accuracy but reduces throughput.

A utility function capturing this balance is:

```
U = α · SortingAccuracy − β · AvgStepsPerDelivery − γ · TotalTime(ms)
```

With baseline weights: **α = 0.60, β = 0.25, γ = 0.15**

- `SortingAccuracy` is the fraction of packages correctly placed (0.0 to 1.0).
- `AvgStepsPerDelivery` penalizes inefficient routing.
- `TotalTime(ms)` penalizes slow overall throughput.

**Effect of doubling α to 1.20:**  
The agent would prioritize correct placement above all else — potentially re-verifying its position before every drop and taking longer, more conservative paths that guarantee it arrives exactly at the bin centroid. In a high-value goods warehouse (pharmaceuticals, electronics), this is the right call. In a low-margin bulk goods facility, the throughput penalty would outweigh the accuracy gain, making a lower α with tighter step-cost penalties more appropriate.

---

## Task 4: Structured Representation

```json
{
  "system_name": "Automated Warehouse Sorting Robot",
  "peas": {
    "performance_measures": [
      "packages_sorted_correctly_per_run",
      "average_steps_per_delivery",
      "false_placement_rate",
      "total_simulation_time_ms"
    ],
    "environment": "Discrete 10x11 grid-based warehouse floor with fixed horizontal shelf obstacles, four labeled destination bins at the far end, and a single conveyor input zone at the top-left — fully known to the robot before operation begins",
    "actuators": [
      "movement_engine_N_S_E_W",
      "pick_up_mechanism",
      "drop_mechanism"
    ],
    "sensors": [
      "position_sensor",
      "adjacent_cell_scanner",
      "package_label_reader",
      "bin_location_map"
    ]
  },
  "environment_classification": {
    "observability": {
      "choice": "Fully Observable",
      "justification": "The robot has complete access to the entire grid, all shelf and bin positions, and the package destination map before the simulation begins — no information is hidden."
    },
    "agents": {
      "choice": "Single-agent",
      "justification": "One robot operates in the warehouse with no competing agents or independently acting entities in the environment."
    },
    "determinism": {
      "choice": "Deterministic",
      "justification": "Given the same starting position and package label, A* always produces the same optimal path and the environment does not introduce randomness into outcomes."
    },
    "episodic_sequential": {
      "choice": "Sequential",
      "justification": "The robot's physical position after each delivery becomes the starting point for the next, so prior actions directly affect the cost and route of future deliveries."
    },
    "static_dynamic": {
      "choice": "Static",
      "justification": "The warehouse grid, shelf layout, and bin positions do not change while the robot is planning or executing movement."
    },
    "discrete_continuous": {
      "choice": "Discrete",
      "justification": "Grid uses integer cell coordinates, movement is one cell per step, and package labels are categorical — there are no continuous-valued state variables."
    }
  },
  "utility_function": "U = 0.60 * SortingAccuracy - 0.25 * AvgStepsPerDelivery - 0.15 * TotalTime_ms"
}
```
