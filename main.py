# -*- coding: utf-8 -*-
"""
Main execution for PERT Analysis - Fight-COVID19 Project
"""

from data import tasks_data
from pert import run_pert
from resource_allocation import allocate_resources
from export import export_results_as_images, draw_pert_diagram, export_resource_allocation


def main():
    """Run complete PERT analysis and resource allocation."""
    # Run PERT analysis (target: 15 months = 450 days)
    results = run_pert(tasks_data, target_duration_days=450)
    
    # Export PERT results
    export_results_as_images(results)
    draw_pert_diagram(tasks_data, results)
    
    # Resource allocation
    allocation = allocate_resources(results, tasks_data)
    export_resource_allocation(allocation)


if __name__ == "__main__":
    main()

