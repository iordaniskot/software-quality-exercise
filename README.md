# Software Quality - PERT Analysis & Project Comparison

A Python-based tool for project management analysis, featuring PERT (Program Evaluation and Review Technique) calculations with critical path analysis, resource allocation, and business project comparison using financial metrics.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)

- [Output](#output)

---

## Features

### PERT Analysis
- Calculate expected time (te) using the formula: `te = (a + 4m + b) / 6`
- Calculate variance using: `variance = ((b - a) / 6)^2`
- Forward and backward pass for scheduling
- Multiple critical path detection
- Final critical path selection (path with maximum variance)
- Probability calculations for project completion

### Resource Allocation
- 4 employees: A, B (seniors), C, D (juniors)
- Priority-based scheduling (critical path tasks first)
- Automatic task assignment based on availability
- Employee compensation calculation
- Gantt chart visualization

### Business Project Comparison
- Net Present Value (NPV) calculation
- Payback Period analysis
- Return on Investment (ROI) using NPV
- Discounted Cash Flow (DCF) with 4% interest rate
- Project ranking and scoring system

---

## Project Structure

```
software Quality/
|-- main.py                  # Main entry point for PERT analysis
|-- project_comparison.py    # Business project comparison module
|-- pert.py                  # PERT calculations and critical path
|-- utils.py                 # Helper functions (forward/backward pass, etc.)
|-- data.py                  # Task definitions and employee data
|-- resource_allocation.py   # Resource allocation with priority scheduling
|-- export.py                # Image generation for PERT outputs
|-- output/                  # Generated images directory
|-- venv/                    # Python virtual environment
|-- README.md                # This file
```

---

## Installation

1. Clone or download the project

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   ```bash
   # macOS/Linux
   source venv/bin/activate
   
   # Windows
   venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install matplotlib pandas scipy
   ```

---

## Usage

### Run PERT Analysis and Resource Allocation

```bash
python main.py
```

This will:
- Calculate PERT metrics for all tasks (TY1-TY12)
- Identify critical paths
- Allocate resources with priority scheduling
- Generate visualization images

### Run Project Comparison

```bash
python project_comparison.py
```

This will:
- Analyze three IT projects (A, B, C)
- Calculate NPV, Payback Period, and ROI
- Generate comparison tables and scoring

---


## Output

All generated images are saved to the `output/` directory:

### PERT Analysis Images
- `pert_table.png` - Task metrics table
- `pert_diagram.png` - Network diagram
- `critical_paths.png` - Critical path visualization
- `project_summary.png` - Project summary statistics

### Resource Allocation Images
- `task_assignments.png` - Task assignment details
- `employee_compensation.png` - Employee cost breakdown
- `gantt_chart.png` - Project timeline

### Project Comparison Images
- `business_analysis_project_a.png` - Project A analysis
- `business_analysis_project_b.png` - Project B analysis
- `business_analysis_project_c.png` - Project C analysis
- `project_comparison.png` - Side-by-side comparison
- `project_scoring.png` - Ranking and recommendation

---

## License

This project was created for educational purposes as part of a Software Quality course.
