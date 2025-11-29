# -*- coding: utf-8 -*-
"""
PERT calculation logic
"""

from utils import (
    compute_expected_times,
    compute_variance,
    compute_std_deviation,
    build_graph,
    topological_sort,
    forward_pass,
    backward_pass,
    compute_total_float,
    find_critical_tasks,
    find_critical_paths,
    compute_critical_path_variance,
    compute_probability_exceeds_duration,
    compute_duration_for_confidence
)


def run_pert(tasks, target_duration_days=None):
    """Run PERT analysis on the given tasks."""
    te = compute_expected_times(tasks)
    variance = compute_variance(tasks)
    std_dev = compute_std_deviation(variance)
    successors, in_degree = build_graph(tasks)
    order = topological_sort(in_degree, successors)

    ES, EF = forward_pass(order, tasks, te)
    project_duration = max(EF.values())

    LS, LF = backward_pass(order, successors, te, project_duration)
    TF = compute_total_float(ES, LS)
    critical_tasks = find_critical_tasks(TF)
    critical_paths = find_critical_paths(order, successors, ES, EF, critical_tasks, tasks)
    
    # Compute variance for each critical path
    critical_path_variances = [compute_critical_path_variance(path, variance) for path in critical_paths]
    
    # Final critical path = path with maximum variance (most uncertainty)
    max_critical_path_variance = max(critical_path_variances) if critical_path_variances else 0
    critical_path_std_dev = max_critical_path_variance ** 0.5
    
    if critical_path_variances:
        final_critical_path = critical_paths[critical_path_variances.index(max_critical_path_variance)]
    else:
        final_critical_path = critical_paths[0] if critical_paths else []
    
    # Default target: 15 months = 15 * 30 = 450 days
    if target_duration_days is None:
        target_duration_days = 15 * 30  # 450 days
    
    # Probability of exceeding target duration
    prob_exceed = compute_probability_exceeds_duration(
        target_duration_days, project_duration, max_critical_path_variance
    )
    
    # Duration for high confidence (99%)
    duration_99, z_99 = compute_duration_for_confidence(
        project_duration, max_critical_path_variance, 0.99
    )
    
    # Duration for 95% confidence
    duration_95, z_95 = compute_duration_for_confidence(
        project_duration, max_critical_path_variance, 0.95
    )

    return {
        "order": order,
        "te": te,
        "variance": variance,
        "std_dev": std_dev,
        "ES": ES,
        "EF": EF,
        "LS": LS,
        "LF": LF,
        "TF": TF,
        "critical_tasks": critical_tasks,
        "critical_paths": critical_paths,
        "final_critical_path": final_critical_path,
        "project_duration": project_duration,
        "critical_path_variance": max_critical_path_variance,
        "critical_path_std_dev": critical_path_std_dev,
        "target_duration_days": target_duration_days,
        "prob_exceed_target": prob_exceed,
        "duration_95_confidence": duration_95,
        "duration_99_confidence": duration_99,
    }
