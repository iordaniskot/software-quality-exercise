# -*- coding: utf-8 -*-
"""
Resource Allocation Module for PERT Project
Assigns employees to work packages to minimize project duration.
"""

from data import tasks_data, employees, SENIOR_EMPLOYEES, JUNIOR_EMPLOYEES, DAYS_PER_MONTH


def get_task_effort(tasks_data):
    """
    Calculate the effort (man-months) required for each task.
    Using expected time te = (a + 4m + b) / 6
    """
    efforts = {}
    for task_id, (preds, (a, m, b)) in tasks_data.items():
        te = (a + 4 * m + b) / 6
        efforts[task_id] = {
            "te_days": te,
            "man_months": te / DAYS_PER_MONTH,
            "predecessors": preds,
            "a": a,
            "m": m,
            "b": b
        }
    return efforts


def allocate_resources(results, tasks_data):
    """
    Allocate employees to work packages to minimize project duration.
    
    Rules:
    - Employees work exclusively on one task from start to finish
    - Only seniors (A, B) can work on critical path tasks
    - Critical path tasks have scheduling priority
    - Tasks start only after all predecessors complete
    """
    
    # Get the final critical path
    final_critical_path = results.get("final_critical_path", results["critical_paths"][0])
    critical_set = set(final_critical_path)
    
    # Get task efforts
    efforts = get_task_effort(tasks_data)
    
    # Build dependency graph for scheduling - use topological order
    order = results["order"]
    
    # Initialize employee schedules
    # Each employee has: current_end_time, assigned_tasks, total_work_days
    employee_schedule = {
        emp: {"end_time": 0, "tasks": [], "total_days": 0}
        for emp in employees
    }
    
    # Initialize task assignments
    # Each task has: assigned_employees, start_time, end_time, duration
    task_assignments = {}
    
    def can_start(task_id):
        """Check if a task can start (all predecessors completed)."""
        preds = tasks_data[task_id][0]
        if not preds:
            return True
        return all(p in task_assignments for p in preds)
    
    def get_earliest_start(task_id):
        """Get earliest possible start time based on ALL predecessors."""
        preds = tasks_data[task_id][0]
        if not preds:
            return 0
        # ALL predecessors must be completed
        return max(task_assignments[p]["end_time"] for p in preds)
    
    def assign_task(task_id):
        """Assign employees to a single task."""
        effort = efforts[task_id]
        man_months_required = effort["man_months"]
        is_critical = task_id in critical_set
        
        # Calculate earliest start time based on ALL predecessors
        earliest_start = get_earliest_start(task_id)
        
        if is_critical:
            # Only senior employees (A, B) can work on critical path
            eligible_employees = SENIOR_EMPLOYEES.copy()
        else:
            # Non-critical: prefer junior employees to free up seniors for critical path
            eligible_employees = JUNIOR_EMPLOYEES + SENIOR_EMPLOYEES
        
        # Find available employees
        available_now = []
        available_later = []
        
        for emp in eligible_employees:
            emp_end = employee_schedule[emp]["end_time"]
            if emp_end <= earliest_start:
                available_now.append((emp, earliest_start))
            else:
                available_later.append((emp, emp_end))
        
        # Sort by availability time
        all_available = sorted(available_now + available_later, key=lambda x: x[1])
        
        if not all_available:
            raise ValueError(f"No eligible employees for task {task_id}")
        
        # Strategy for critical tasks: Use BOTH senior employees to minimize duration
        # Strategy for non-critical: Use minimum employees needed
        
        best_assignment = None
        best_end_time = float('inf')
        
        max_employees = len(all_available)
        
        # Try different numbers of employees
        for num_employees in range(1, max_employees + 1):
            # Take the first num_employees (sorted by earliest availability)
            selected = all_available[:num_employees]
            
            # Task can only start when ALL selected employees are available AND after predecessors
            task_start = max(emp_time for emp, emp_time in selected)
            task_start = max(task_start, earliest_start)
            
            # Duration with this many employees
            total_availability = sum(employees[emp]["availability"] for emp, _ in selected)
            duration_months = man_months_required / total_availability
            duration_days = duration_months * DAYS_PER_MONTH
            
            task_end = task_start + duration_days
            
            if task_end < best_end_time:
                best_end_time = task_end
                best_assignment = {
                    "employees": [emp for emp, _ in selected],
                    "start_time": task_start,
                    "end_time": task_end,
                    "duration_days": duration_days,
                    "man_months": man_months_required,
                    "is_critical": is_critical
                }
        
        # Apply the best assignment
        task_assignments[task_id] = best_assignment
        
        # Update employee schedules
        for emp in best_assignment["employees"]:
            employee_schedule[emp]["end_time"] = best_assignment["end_time"]
            employee_schedule[emp]["tasks"].append(task_id)
            emp_availability = employees[emp]["availability"]
            emp_days = best_assignment["duration_days"] * emp_availability
            employee_schedule[emp]["total_days"] += emp_days
    
    # PRIORITY SCHEDULING:
    # 1. Critical path tasks have FIRST priority
    # 2. If a critical task is blocked (predecessors not done), schedule non-critical tasks
    # 3. Keep checking until all tasks are scheduled
    
    # Separate tasks into critical and non-critical (maintaining topological order)
    critical_tasks = [t for t in order if t in critical_set]
    non_critical_tasks = [t for t in order if t not in critical_set]
    
    remaining_critical = set(critical_tasks)
    remaining_non_critical = set(non_critical_tasks)
    
    while remaining_critical or remaining_non_critical:
        scheduled_this_round = False
        
        # FIRST: Try to schedule any ready critical path task
        for task_id in critical_tasks:
            if task_id in remaining_critical and can_start(task_id):
                assign_task(task_id)
                remaining_critical.remove(task_id)
                scheduled_this_round = True
                break  # Re-evaluate priorities after each assignment
        
        if scheduled_this_round:
            continue
        
        # SECOND: If no critical task is ready, schedule a non-critical task
        for task_id in non_critical_tasks:
            if task_id in remaining_non_critical and can_start(task_id):
                assign_task(task_id)
                remaining_non_critical.remove(task_id)
                scheduled_this_round = True
                break
        
        if not scheduled_this_round:
            # This shouldn't happen if dependencies are correct
            raise ValueError(f"Deadlock: Cannot schedule any task. "
                           f"Remaining critical: {remaining_critical}, "
                           f"Remaining non-critical: {remaining_non_critical}")
    
    # Calculate project duration
    project_duration_days = max(ta["end_time"] for ta in task_assignments.values())
    project_duration_months = project_duration_days / DAYS_PER_MONTH
    
    # Calculate employee compensation
    employee_compensation = {}
    total_compensation = 0
    
    for emp, schedule in employee_schedule.items():
        # Compensation = months worked * salary
        months_worked = schedule["total_days"] / DAYS_PER_MONTH
        compensation = months_worked * employees[emp]["salary"]
        employee_compensation[emp] = {
            "tasks": schedule["tasks"],
            "total_days": schedule["total_days"],
            "months_worked": months_worked,
            "salary_per_month": employees[emp]["salary"],
            "total_compensation": compensation
        }
        total_compensation += compensation
    
    return {
        "task_assignments": task_assignments,
        "employee_schedule": employee_schedule,
        "employee_compensation": employee_compensation,
        "total_compensation": total_compensation,
        "project_duration_days": project_duration_days,
        "project_duration_months": project_duration_months,
        "critical_path": final_critical_path,
        "efforts": efforts
    }

