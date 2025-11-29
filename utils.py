# -*- coding: utf-8 -*-
"""
Utility functions for PERT calculations
"""

from collections import defaultdict, deque


def compute_expected_times(tasks):
    """Compute expected durations using te = (a + 4m + b)/6."""
    te = {}
    for name, (_, (a, m, b)) in tasks.items():
        te[name] = (a + 4*m + b) / 6
    return te


def compute_variance(tasks):
    """Compute variance for each task using σ² = ((b - a) / 6)²."""
    variance = {}
    for name, (_, (a, m, b)) in tasks.items():
        variance[name] = ((b - a) / 6) ** 2
    return variance


def compute_std_deviation(variance):
    """Compute standard deviation for each task (σ = √σ²)."""
    import math
    return {task: math.sqrt(var) for task, var in variance.items()}


def build_graph(tasks):
    """Build successor list & in-degree for topological ordering."""
    successors = defaultdict(list)
    in_degree = defaultdict(int)

    for task, (preds, _) in tasks.items():
        if task not in in_degree:
            in_degree[task] = 0
        for p in preds:
            successors[p].append(task)
            in_degree[task] += 1

    return successors, in_degree


def topological_sort(in_degree, successors):
    """Perform Kahn's topological sorting."""
    q = deque([n for n, deg in in_degree.items() if deg == 0])
    order = []

    while q:
        node = q.popleft()
        order.append(node)
        for suc in successors[node]:
            in_degree[suc] -= 1
            if in_degree[suc] == 0:
                q.append(suc)

    return order


def forward_pass(order, tasks, te):
    """Compute ES and EF for each task."""
    ES, EF = {}, {}
    for task in order:
        preds = tasks[task][0]
        ES[task] = 0 if not preds else max(EF[p] for p in preds)
        EF[task] = ES[task] + te[task]
    return ES, EF


def backward_pass(order, successors, te, project_duration):
    """Compute LS and LF for each task."""
    LS, LF = {}, {}

    for task in reversed(order):
        if not successors[task]:  # if no successors → it's an end node
            LF[task] = project_duration
        else:
            LF[task] = min(LS[s] for s in successors[task])
        LS[task] = LF[task] - te[task]

    return LS, LF


def compute_total_float(ES, LS):
    """Compute Total Float (TF = LS - ES)."""
    return {task: LS[task] - ES[task] for task in ES}


def find_critical_tasks(TF):
    """Critical tasks have TF = 0."""
    return [task for task, tf in TF.items() if abs(tf) < 1e-6]


def dfs_critical_paths(start, critical_set, successors, ES, EF, end_nodes, path, paths):
    """DFS to find all critical paths."""
    if start in end_nodes:
        paths.append(list(path))
        return

    for suc in successors[start]:
        if suc in critical_set and abs(ES[suc] - EF[start]) < 1e-6:
            path.append(suc)
            dfs_critical_paths(suc, critical_set, successors, ES, EF, end_nodes, path, paths)
            path.pop()


def find_critical_paths(order, successors, ES, EF, critical_tasks, tasks_data):
    """Find all critical paths."""
    critical_set = set(critical_tasks)
    start_nodes = [t for t in order if not tasks_data[t][0]]
    end_nodes = [t for t in order if not successors[t]]

    paths = []
    for s in start_nodes:
        if s in critical_set:
            dfs_critical_paths(s, critical_set, successors, ES, EF, end_nodes, [s], paths)
    return paths


def compute_critical_path_variance(critical_path, variance):
    """
    Compute the total variance of a critical path.
    For independent activities, variances are additive: σ²_path = Σσ²_i
    """
    return sum(variance[task] for task in critical_path)


def compute_probability_exceeds_duration(target_days, project_duration, path_variance):
    """
    Compute the probability that the project will exceed a target duration.
    Uses the Central Limit Theorem - project duration is approximately normal.
    
    P(T > target) = P(Z > (target - μ) / σ)
    where μ = expected project duration, σ = √(path variance)
    """
    import math
    from scipy import stats
    
    path_std_dev = math.sqrt(path_variance)
    
    if path_std_dev == 0:
        return 0.0 if project_duration <= target_days else 1.0
    
    # Z-score
    z = (target_days - project_duration) / path_std_dev
    
    # P(T > target) = 1 - Φ(z) = P(Z > z)
    probability = 1 - stats.norm.cdf(z)
    
    return probability


def compute_duration_for_confidence(project_duration, path_variance, confidence_level=0.99):
    """
    Compute the duration needed to complete the project with a given confidence level.
    
    Find T such that P(completion <= T) = confidence_level
    T = μ + z * σ
    where z is the z-score for the confidence level
    """
    import math
    from scipy import stats
    
    path_std_dev = math.sqrt(path_variance)
    
    # Get z-score for the confidence level
    z = stats.norm.ppf(confidence_level)
    
    # Calculate duration
    duration = project_duration + z * path_std_dev
    
    return duration, z
