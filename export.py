# -*- coding: utf-8 -*-
"""
Export functions for PERT Analysis - generates images and diagrams
"""

import os
import math
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
from matplotlib import patches
import pandas as pd

from data import task_names, tasks_data as original_tasks_data


def save_table_as_image(df, title, filename, col_widths=None):
    """Save a DataFrame as a styled table image."""
    fig_width = 14 if col_widths else 12
    fig, ax = plt.subplots(figsize=(fig_width, max(3, len(df) * 0.5 + 1)))
    ax.axis('off')
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    
    # Create table
    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        cellLoc='center',
        loc='center'
    )
    
    # Style the table
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.8)
    
    # Set custom column widths if provided
    if col_widths:
        for j, width in enumerate(col_widths):
            for i in range(len(df) + 1):  # +1 for header
                cell = table[(i, j)]
                cell.set_width(width)
    
    # Style header
    for j, col in enumerate(df.columns):
        cell = table[(0, j)]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    
    # Style data rows with alternating colors
    for i in range(1, len(df) + 1):
        for j in range(len(df.columns)):
            cell = table[(i, j)]
            if i % 2 == 0:
                cell.set_facecolor('#D6DCE5')
            else:
                cell.set_facecolor('#FFFFFF')
    
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close()
    print(f"Saved: {filename}")


def export_results_as_images(results, output_dir="output"):
    """Export PERT analysis results as image files."""
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. PERT Table with initial data and legend
    pert_data = []
    for t in results["order"]:
        # Get original a, m, b values
        _, (a, m, b) = original_tasks_data[t]
        predecessors = original_tasks_data[t][0]
        pred_str = ", ".join(predecessors) if predecessors else "-"
        
        pert_data.append({
            "Task": t,
            "Pred": pred_str,
            "a": f"{a}",
            "m": f"{m}",
            "b": f"{b}",
            "te": f"{results['te'][t]:.1f}",
            "σ²": f"{results['variance'][t]:.2f}",
            "σ": f"{results['std_dev'][t]:.2f}",
            "ES": f"{results['ES'][t]:.1f}",
            "EF": f"{results['EF'][t]:.1f}",
            "LS": f"{results['LS'][t]:.1f}",
            "LF": f"{results['LF'][t]:.1f}",
            "TF": f"{results['TF'][t]:.1f}"
        })
    df_pert = pd.DataFrame(pert_data)
    
    # Create PERT table with legend
    save_pert_table_with_legend(df_pert, "PERT Analysis Table", os.path.join(output_dir, "pert_table.png"))
    
    # 2. Project Summary
    summary_data = [
        {"Property": "Project Duration", "Value": f"{results['project_duration']} days"},
        {"Property": "Critical Tasks", "Value": ", ".join(results["critical_tasks"])}
    ]
    df_summary = pd.DataFrame(summary_data)
    save_table_as_image(df_summary, "Project Summary", os.path.join(output_dir, "project_summary.png"))
    
    # 3. Critical Paths
    paths_data = []
    max_std_dev = 0
    final_path_index = 0
    
    for i, path in enumerate(results["critical_paths"], start=1):
        duration = sum(results["te"][t] for t in path)
        path_variance = sum(results["variance"][t] for t in path)
        path_std_dev = math.sqrt(path_variance)
        
        # Track the path with the biggest σ
        if path_std_dev > max_std_dev:
            max_std_dev = path_std_dev
            final_path_index = i - 1  # 0-based index
        
        paths_data.append({
            "#": f"Path {i}",
            "Path": " → ".join(path),
            "Duration": f"{duration:.1f} days",
            "σ²": f"{path_variance:.2f}",
            "σ": f"{path_std_dev:.2f}"
        })
    
    # Add the "Final" row with the critical path that has the biggest σ
    final_path = results["critical_paths"][final_path_index]
    final_duration = sum(results["te"][t] for t in final_path)
    final_variance = sum(results["variance"][t] for t in final_path)
    final_std_dev = math.sqrt(final_variance)
    
    paths_data.append({
        "#": "FINAL",
        "Path": " → ".join(final_path),
        "Duration": f"{final_duration:.1f} days",
        "σ²": f"{final_variance:.2f}",
        "σ": f"{final_std_dev:.2f}"
    })
    
    # Store the final critical path in results for use in diagram
    results["final_critical_path"] = final_path
    
    df_paths = pd.DataFrame(paths_data)
    # Custom column widths: #=0.08, Path=0.5, Duration=0.15, σ²=0.1, σ=0.1
    save_table_as_image(df_paths, "Critical Paths", os.path.join(output_dir, "critical_paths.png"),
                        col_widths=[0.08, 0.50, 0.15, 0.10, 0.10])
    
    print(f"\nAll images saved to '{output_dir}/' folder!")


def save_pert_table_with_legend(df, title, filename):
    """Save the PERT table with a legend explaining the columns."""
    fig_height = max(6, len(df) * 0.5 + 4)  # Extra space for legend
    fig, ax = plt.subplots(figsize=(16, fig_height))
    ax.axis('off')
    ax.set_title(title, fontsize=18, fontweight='bold', pad=20)
    
    # Create table
    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        cellLoc='center',
        loc='upper center',
        bbox=[0, 0.25, 1, 0.72]  # Leave space at bottom for legend
    )
    
    # Style the table
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1.0, 1.8)
    
    # Style header
    for j, col in enumerate(df.columns):
        cell = table[(0, j)]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    
    # Style data rows with alternating colors
    for i in range(1, len(df) + 1):
        for j in range(len(df.columns)):
            cell = table[(i, j)]
            if i % 2 == 0:
                cell.set_facecolor('#D6DCE5')
            else:
                cell.set_facecolor('#FFFFFF')
    
    # Add legend at the bottom
    legend_text = """
Legend:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Input Data:                                              Calculated Values:
• Pred = Predecessors (dependencies)                     • te = Expected Time = (a + 4m + b) / 6
• a = Optimistic time estimate (days)                    • σ² = Variance = ((b - a) / 6)²
• m = Most likely time estimate (days)                   • σ = Standard Deviation = √σ²
• b = Pessimistic time estimate (days)                   • ES = Early Start, EF = Early Finish
                                                         • LS = Late Start, LF = Late Finish
                                                         • TF = Total Float = LS - ES (slack time)
"""
    
    ax.text(0.5, 0.12, legend_text, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', horizontalalignment='center',
            family='monospace',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#F5F5F5', edgecolor='#CCCCCC'))
    
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close()
    print(f"Saved: {filename}")


def draw_pert_diagram(tasks_data, results, output_dir="output", filename="pert_diagram.png", project_start_date="01/01/2021"):
    """
    Draw a professional PERT (activity-on-node) diagram and save it as an image.
    Each task box has the format:
    ---------------------------
    i     |   TE (duration)
    ---------------------------
    task name
    ---------------------------
    start date | end date
    
    Only the final critical path (with biggest σ) is highlighted.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Parse project start date
    start_date = datetime.strptime(project_start_date, "%d/%m/%Y")
    
    # Determine the final critical path (the one with biggest σ)
    if "final_critical_path" in results:
        final_critical_path = set(results["final_critical_path"])
    else:
        # Calculate it if not already computed
        max_std_dev = 0
        final_path = results["critical_paths"][0] if results["critical_paths"] else []
        for path in results["critical_paths"]:
            path_variance = sum(results["variance"][t] for t in path)
            path_std_dev = math.sqrt(path_variance)
            if path_std_dev > max_std_dev:
                max_std_dev = path_std_dev
                final_path = path
        final_critical_path = set(final_path)

    # Compute "levels" based on longest path length from start (for horizontal layout)
    levels = {}

    def compute_level(task):
        if task in levels:
            return levels[task]
        preds = tasks_data[task][0]
        if not preds:
            lvl = 0
        else:
            lvl = max(compute_level(p) + 1 for p in preds)
        levels[task] = lvl
        return lvl

    for t in tasks_data.keys():
        compute_level(t)

    # Group tasks by level
    level_to_tasks = {}
    for t, lvl in levels.items():
        level_to_tasks.setdefault(lvl, []).append(t)

    # Sort levels and tasks within levels
    sorted_levels = sorted(level_to_tasks.keys())
    
    # Use only the final critical path (with biggest σ) for highlighting
    critical_tasks = final_critical_path

    # Calculate figure size based on network
    max_tasks_per_level = max(len(level_to_tasks[lvl]) for lvl in sorted_levels)
    num_levels = len(sorted_levels)
    
    fig_width = max(18, num_levels * 4)
    fig_height = max(12, max_tasks_per_level * 3)
    
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.set_aspect('equal')
    ax.axis("off")
    ax.set_title("PERT Network Diagram", fontsize=20, fontweight="bold", pad=30)

    # Node dimensions - adjusted for 3-row design
    box_width = 2.8
    box_height = 2.0
    row_height = box_height / 3  # Each row takes 1/3 of the box
    x_spacing = 4.5
    y_spacing = 3.2

    # Calculate positions
    positions = {}
    
    for lvl in sorted_levels:
        tasks_at_level = sorted(level_to_tasks[lvl])
        n = len(tasks_at_level)
        x = lvl * x_spacing + 2
        
        # Center vertically
        total_height = (n - 1) * y_spacing
        start_y = total_height / 2
        
        for i, task in enumerate(tasks_at_level):
            y = start_y - i * y_spacing
            positions[task] = (x, y)

    # Build a set of edges that are on the final critical path
    final_critical_edges = set()
    final_path_list = results.get("final_critical_path", [])
    for i in range(len(final_path_list) - 1):
        final_critical_edges.add((final_path_list[i], final_path_list[i + 1]))

    # Draw arrows first (so they appear behind boxes)
    for task, (preds, _) in tasks_data.items():
        x2, y2 = positions[task]
        for p in preds:
            x1, y1 = positions[p]
            
            # Check if this edge is on the final critical path
            is_critical_edge = (p, task) in final_critical_edges
            
            # Calculate arrow start and end points
            start_x = x1 + box_width / 2 + 0.05
            end_x = x2 - box_width / 2 - 0.05
            
            # Draw curved arrow if there's vertical offset
            if abs(y1 - y2) > 0.1:
                ax.annotate(
                    "",
                    xy=(end_x, y2),
                    xytext=(start_x, y1),
                    arrowprops=dict(
                        arrowstyle="-|>",
                        connectionstyle=f"arc3,rad={0.15 if y1 > y2 else -0.15}",
                        lw=2.5 if is_critical_edge else 1.5,
                        color="#C00000" if is_critical_edge else "#666666",
                        mutation_scale=15
                    )
                )
            else:
                # Straight arrow
                ax.annotate(
                    "",
                    xy=(end_x, y2),
                    xytext=(start_x, y1),
                    arrowprops=dict(
                        arrowstyle="-|>",
                        lw=2.5 if is_critical_edge else 1.5,
                        color="#C00000" if is_critical_edge else "#666666",
                        mutation_scale=15
                    )
                )

    # Draw task boxes
    for task in tasks_data.keys():
        x, y = positions[task]
        is_critical = task in critical_tasks
        
        # Box colors
        edge_color = "black"
        face_color = "white"
        
        # Main box outline
        rect = patches.Rectangle(
            (x - box_width / 2, y - box_height / 2),
            box_width,
            box_height,
            edgecolor=edge_color,
            facecolor=face_color,
            linewidth=2 if is_critical else 1
        )
        ax.add_patch(rect)
        
        # Horizontal divider lines
        line1_y = y + box_height / 2 - row_height  # After first row
        line2_y = y - box_height / 2 + row_height  # Before last row
        
        ax.plot([x - box_width / 2, x + box_width / 2], [line1_y, line1_y], 
                color=edge_color, linewidth=1)
        ax.plot([x - box_width / 2, x + box_width / 2], [line2_y, line2_y], 
                color=edge_color, linewidth=1)
        
        # Vertical divider in first row (between i and TE)
        ax.plot([x, x], [y + box_height / 2, line1_y], 
                color=edge_color, linewidth=1)
        
        # Vertical divider in last row (between start and end date)
        ax.plot([x, x], [line2_y, y - box_height / 2], 
                color=edge_color, linewidth=1)
        
        # Get values
        te = results['te'][task]
        es = results['ES'][task]
        ef = results['EF'][task]
        
        # Calculate dates
        task_start = start_date + timedelta(days=int(es))
        task_end = start_date + timedelta(days=int(ef))
        start_str = task_start.strftime("%d/%m/%Y")
        end_str = task_end.strftime("%d/%m/%Y")
        
        # Extract task number (e.g., "1" from "TY1")
        task_num = task.replace("TY", "")
        
        # ROW 1: Task number (left) | Duration in days (right)
        row1_y = y + box_height / 2 - row_height / 2
        ax.text(x - box_width / 4, row1_y, task_num,
                ha="center", va="center", fontsize=12, fontweight="bold")
        ax.text(x + box_width / 4, row1_y, f"{te:.0f}d",
                ha="center", va="center", fontsize=11)
        
        # ROW 2: Task name (centered, can be multiline)
        row2_y = y
        task_name = task_names.get(task, task)
        ax.text(x, row2_y, f"{task}: {task_name}",
                ha="center", va="center", fontsize=9, fontweight="bold",
                wrap=True)
        
        # ROW 3: Start date (left) | End date (right)
        row3_y = y - box_height / 2 + row_height / 2
        ax.text(x - box_width / 4, row3_y, start_str,
                ha="center", va="center", fontsize=8)
        ax.text(x + box_width / 4, row3_y, end_str,
                ha="center", va="center", fontsize=8)

    # Add legend
    legend_x = 1
    legend_y = -max_tasks_per_level * y_spacing / 2 - 2
    
    ax.text(legend_x, legend_y, "d = days", 
            ha="left", va="center", fontsize=10, style='italic')

    # Set axis limits with padding
    all_x = [pos[0] for pos in positions.values()]
    all_y = [pos[1] for pos in positions.values()]
    ax.set_xlim(min(all_x) - 2, max(all_x) + 2)
    ax.set_ylim(min(all_y) - 3.5, max(all_y) + 2)

    plt.tight_layout()
    output_path = os.path.join(output_dir, filename)
    plt.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="white", edgecolor="none")
    plt.close()
    print(f"Saved: {output_path}")


def export_resource_allocation(allocation, output_dir="output"):
    """Export resource allocation results as images."""
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Task Assignment Table
    task_data = []
    for task_id, assignment in allocation["task_assignments"].items():
        task_data.append({
            "Task": task_id,
            "Employees": ", ".join(assignment["employees"]),
            "Start (days)": f"{assignment['start_time']:.1f}",
            "End (days)": f"{assignment['end_time']:.1f}",
            "Duration (days)": f"{assignment['duration_days']:.1f}",
            "Man-Months": f"{assignment['man_months']:.2f}"
        })
    df_tasks = pd.DataFrame(task_data)
    save_table_as_image(df_tasks, "Task Assignments", os.path.join(output_dir, "task_assignments.png"))
    
    # 2. Employee Compensation Table
    comp_data = []
    for emp, comp in allocation["employee_compensation"].items():
        # Format tasks list with line breaks if too long
        tasks_list = comp["tasks"]
        tasks_str = ", ".join(tasks_list)
        comp_data.append({
            "Employee": emp,
            "Tasks": tasks_str,
            "Days Worked": f"{comp['total_days']:.1f}",
            "Months Worked": f"{comp['months_worked']:.2f}",
            "Salary/Month": f"€{comp['salary_per_month']}",
            "Total Compensation": f"€{comp['total_compensation']:.2f}"
        })
    # Add total row
    comp_data.append({
        "Employee": "TOTAL",
        "Tasks": "-",
        "Days Worked": "-",
        "Months Worked": "-",
        "Salary/Month": "-",
        "Total Compensation": f"€{allocation['total_compensation']:.2f}"
    })
    df_comp = pd.DataFrame(comp_data)
    # Set column widths: Employee, Tasks (wider), Days, Months, Salary, Total
    comp_col_widths = [0.08, 0.35, 0.12, 0.12, 0.13, 0.15]
    save_table_as_image(df_comp, "Employee Compensation", os.path.join(output_dir, "employee_compensation.png"), col_widths=comp_col_widths)
    
    # Gantt Chart
    draw_gantt_chart(allocation, output_dir)
    
    print(f"\nResource allocation images saved to '{output_dir}/' folder!")


def draw_gantt_chart(allocation, output_dir="output", filename="gantt_chart.png"):
    """Draw a Gantt chart showing task assignments and employee schedules."""
    os.makedirs(output_dir, exist_ok=True)
    
    task_assignments = allocation["task_assignments"]
    critical_path = set(allocation["critical_path"])
    
    # Employee colors
    employee_colors = {
        "A": "#E74C3C",  # Red
        "B": "#3498DB",  # Blue
        "C": "#2ECC71",  # Green
        "D": "#F39C12",  # Orange
    }
    
    # Create figure
    num_tasks = len(task_assignments)
    fig, ax = plt.subplots(figsize=(16, max(8, num_tasks * 0.6)))
    
    ax.set_title("Personnel Assignment Gantt Chart", fontsize=16, fontweight="bold", pad=20)
    
    # Task order (topological)
    task_list = list(task_assignments.keys())
    
    # Draw bars
    for i, task_id in enumerate(task_list):
        assignment = task_assignments[task_id]
        start = assignment["start_time"]
        duration = assignment["duration_days"]
        employees = assignment["employees"]
        
        y_pos = num_tasks - i - 1
        
        # Draw bar with stripes for multiple employees
        bar_height = 0.6
        num_emp = len(employees)
        stripe_height = bar_height / num_emp
        
        for j, emp in enumerate(employees):
            color = employee_colors[emp]
            y_stripe = y_pos - bar_height/2 + j * stripe_height
            ax.barh(y_stripe + stripe_height/2, duration, left=start, height=stripe_height * 0.9,
                    color=color, edgecolor="black", linewidth=0.5, alpha=0.8)
        
        # Add task label
        is_critical = task_id in critical_path
        label_style = "bold" if is_critical else "normal"
        ax.text(-5, y_pos, task_id, ha="right", va="center", fontsize=10, 
                fontweight=label_style, color="#C00000" if is_critical else "black")
        
        # Add employee labels on bar
        emp_text = ", ".join(employees)
        ax.text(start + duration/2, y_pos, emp_text, ha="center", va="center", 
                fontsize=8, fontweight="bold", color="white")
    
    # Formatting
    ax.set_xlabel("Days", fontsize=12)
    ax.set_ylabel("Tasks", fontsize=12)
    ax.set_yticks(range(num_tasks))
    ax.set_yticklabels([])  # Remove y-axis tick labels (we have our own)
    ax.set_xlim(-20, allocation["project_duration_days"] + 20)
    ax.set_ylim(-0.5, num_tasks - 0.5)
    
    # Add grid
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.axvline(x=0, color="black", linewidth=1)
    
    # Add legend
    legend_elements = []
    for emp, color in employee_colors.items():
        from matplotlib.patches import Patch
        legend_elements.append(Patch(facecolor=color, edgecolor="black", label=f"Employee {emp}"))
    ax.legend(handles=legend_elements, loc="upper right", fontsize=10)
    
    # Add project duration line
    ax.axvline(x=allocation["project_duration_days"], color="red", linewidth=2, linestyle="--")
    ax.text(allocation["project_duration_days"], num_tasks - 0.3, 
            f"Project End\n{allocation['project_duration_days']:.0f} days", 
            ha="center", va="bottom", fontsize=9, color="red", fontweight="bold")
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, filename)
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="white", edgecolor="none")
    plt.close()
    print(f"Saved: {output_path}")

