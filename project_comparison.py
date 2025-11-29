# -*- coding: utf-8 -*-
"""
Project Comparison Analysis
Compare three IT projects using NPV, Payback Period, and ROI.
"""

import os
import math
import matplotlib.pyplot as plt
import pandas as pd

# Interest rate
INTEREST_RATE = 0.04  # 4%
OUTPUT_DIR = "output"


def dcf(t):
    """Calculate Discount Factor: DCF = (1 + i)^-t, rounded to 3 decimals."""
    return round((1 + INTEREST_RATE) ** (-t), 3)


def save_table_as_image(df, title, filename, highlight_row=None):
    """Save a DataFrame as a styled table image."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    fig_height = max(4, len(df) * 0.5 + 2)
    fig, ax = plt.subplots(figsize=(14, fig_height))
    ax.axis('off')
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    
    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        cellLoc='center',
        loc='center'
    )
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.8)
    
    # Style header
    for j in range(len(df.columns)):
        cell = table[(0, j)]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    
    # Style data rows
    for i in range(1, len(df) + 1):
        for j in range(len(df.columns)):
            cell = table[(i, j)]
            if highlight_row is not None and i - 1 == highlight_row:
                cell.set_facecolor('#C6EFCE')
                cell.set_text_props(fontweight='bold')
            elif i % 2 == 0:
                cell.set_facecolor('#D6DCE5')
            else:
                cell.set_facecolor('#FFFFFF')
    
    plt.tight_layout()
    filepath = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close()
    print(f"Saved: {filepath}")


def calculate_project_a():
    """Project A: Smartwatch application"""
    investment = 28000
    monthly_profit = 1800
    dev_time_months = 12
    
    cash_flows = {
        0: -investment,
        1: 0,
        2: monthly_profit * 12,
        3: monthly_profit * 12,
        4: monthly_profit * 12,
        5: monthly_profit * 12,
    }
    
    # Calculate NPV
    npv = sum(cf * dcf(year) for year, cf in cash_flows.items())
    
    # Payback period
    months_to_payback = math.ceil(investment / monthly_profit)
    payback_months = dev_time_months + months_to_payback
    
    # ROI
    roi = (npv / investment) * 100
    
    # Cash flow details for table
    cf_details = []
    for year, cf in cash_flows.items():
        discount = dcf(year)
        pv = cf * discount
        cf_details.append({
            "Year": year,
            "Cash Flow": f"€{cf:,}",
            "DCF": f"{discount:.3f}",
            "Present Value": f"€{pv:,.2f}"
        })
    
    return {
        "name": "Project A",
        "description": "Smartwatch Application",
        "investment": investment,
        "npv": npv,
        "payback_months": payback_months,
        "payback_years": payback_months / 12,
        "roi": roi,
        "cash_flows": cf_details,
        "details": [
            f"Initial Investment: €{investment:,}",
            f"Development Time: {dev_time_months} months",
            f"Monthly Profit: €{monthly_profit:,} for 4 years after completion"
        ]
    }


def calculate_project_b():
    """Project B: Local government application"""
    investment = 15000
    guarantee = 15000
    monthly_profit = 2000
    dev_time_months = 24
    
    cash_flows = {
        0: -investment - guarantee,
        1: 0,
        2: guarantee,
        3: monthly_profit * 12,
        4: monthly_profit * 12,
        5: monthly_profit * 12,
    }
    
    npv = sum(cf * dcf(year) for year, cf in cash_flows.items())
    
    months_to_payback = math.ceil(investment / monthly_profit)
    payback_months = dev_time_months + months_to_payback
    
    roi = (npv / investment) * 100
    
    cf_details = []
    for year, cf in cash_flows.items():
        discount = dcf(year)
        pv = cf * discount
        cf_details.append({
            "Year": year,
            "Cash Flow": f"€{cf:,}",
            "DCF": f"{discount:.3f}",
            "Present Value": f"€{pv:,.2f}"
        })
    
    return {
        "name": "Project B",
        "description": "Local Government Application",
        "investment": investment,
        "npv": npv,
        "payback_months": payback_months,
        "payback_years": payback_months / 12,
        "roi": roi,
        "cash_flows": cf_details,
        "details": [
            f"Initial Investment: €{investment:,}",
            f"Guarantee Deposit: €{guarantee:,} (returned in year 2)",
            f"Development Time: 2 years",
            f"Monthly Maintenance Profit: €{monthly_profit:,}"
        ]
    }


def calculate_project_c():
    """Project C: Electronic vending machine"""
    investment = 13000
    monthly_profit = 1200
    annual_profit = monthly_profit * 12  # €14,400/year
    install_time_months = 6
    
    # Cash flows - profits start at t=0.5 (after 6 months installation)
    # 5-year analysis: from month 7 to month 60 = 54 months of profit
    cash_flows = {
        0: -investment,
        0.5: annual_profit,        # Year 1 profits (months 7-18)
        1.5: annual_profit,        # Year 2 profits (months 19-30)
        2.5: annual_profit,        # Year 3 profits (months 31-42)
        3.5: annual_profit,        # Year 4 profits (months 43-54)
        4.5: monthly_profit * 6,   # Final 6 months (months 55-60)
    }
    
    npv = sum(cf * dcf(year) for year, cf in cash_flows.items())
    
    months_to_payback = math.ceil(investment / monthly_profit)
    payback_months = install_time_months + months_to_payback
    
    roi = (npv / investment) * 100
    
    cf_details = []
    for year, cf in cash_flows.items():
        discount = dcf(year)
        pv = cf * discount
        cf_details.append({
            "Year": f"{year}",
            "Cash Flow": f"€{cf:,}",
            "DCF": f"{discount:.3f}",
            "Present Value": f"€{pv:,.2f}"
        })
    
    return {
        "name": "Project C",
        "description": "Electronic Vending Machine",
        "investment": investment,
        "npv": npv,
        "payback_months": payback_months,
        "payback_years": payback_months / 12,
        "roi": roi,
        "cash_flows": cf_details,
        "details": [
            f"Initial Investment: €{investment:,}",
            f"Installation Time: {install_time_months} months",
            f"Monthly Profit: €{monthly_profit:,}",
            f"Profits start at t=0.5 years"
        ]
    }


def export_project_analysis(project):
    """Export individual project analysis as image."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.axis('off')
    
    # Title
    ax.set_title(f"{project['name']}: {project['description']}\nBusiness Analysis", 
                 fontsize=18, fontweight='bold', pad=20)
    
    # Project details box
    details_text = "\n".join(project['details'])
    ax.text(0.02, 0.95, "Project Details:", transform=ax.transAxes, 
            fontsize=12, fontweight='bold', verticalalignment='top')
    ax.text(0.02, 0.88, details_text, transform=ax.transAxes, 
            fontsize=11, verticalalignment='top', family='monospace',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#F0F0F0', edgecolor='#CCCCCC'))
    
    # Cash flow table
    df = pd.DataFrame(project['cash_flows'])
    
    # Add NPV row
    npv_row = {"Year": "NPV", "Cash Flow": "-", "DCF": "-", "Present Value": f"€{project['npv']:,.2f}"}
    df = pd.concat([df, pd.DataFrame([npv_row])], ignore_index=True)
    
    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        cellLoc='center',
        loc='center',
        bbox=[0.05, 0.25, 0.9, 0.55]
    )
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.0, 1.8)
    
    # Style header
    for j in range(len(df.columns)):
        cell = table[(0, j)]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    
    # Style rows
    for i in range(1, len(df) + 1):
        for j in range(len(df.columns)):
            cell = table[(i, j)]
            if i == len(df):  # NPV row
                cell.set_facecolor('#C6EFCE')
                cell.set_text_props(fontweight='bold')
            elif i % 2 == 0:
                cell.set_facecolor('#D6DCE5')
            else:
                cell.set_facecolor('#FFFFFF')
    
    # Summary metrics table
    summary_data = [
        ["NPV (5 years):", f"€{project['npv']:,.2f}"],
        ["Payback Period:", f"{project['payback_months']} months"],
        ["ROI (using NPV):", f"{project['roi']:.2f}%"],
    ]
    
    summary_table = ax.table(
        cellText=summary_data,
        cellLoc='left',
        loc='center',
        bbox=[0.3, 0.02, 0.4, 0.18]
    )
    
    summary_table.auto_set_font_size(False)
    summary_table.set_fontsize(12)
    summary_table.scale(1.0, 2.0)
    
    # Style summary table
    for i in range(3):
        # Label column
        cell_label = summary_table[(i, 0)]
        cell_label.set_facecolor('#E2EFDA')
        cell_label.set_text_props(fontweight='bold')
        cell_label.set_edgecolor('#70AD47')
        
        # Value column
        cell_value = summary_table[(i, 1)]
        cell_value.set_facecolor('#E2EFDA')
        cell_value.set_text_props(fontweight='bold')
        cell_value.set_edgecolor('#70AD47')
    
    plt.tight_layout()
    filename = f"business_analysis_{project['name'].replace(' ', '_').lower()}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close()
    print(f"Saved: {filepath}")


def export_comparison_table(projects):
    """Export comparison table as image."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Find best values for highlighting
    best_npv = max(p['npv'] for p in projects)
    best_payback = min(p['payback_months'] for p in projects)
    best_roi = max(p['roi'] for p in projects)
    
    fig, ax = plt.subplots(figsize=(16, 10))
    ax.axis('off')
    ax.set_title("Project Comparison Summary\n(Interest Rate: 4%, DCF precision: 3 decimals)", 
                 fontsize=18, fontweight='bold', pad=20)
    
    # Comparison data
    comparison_data = [
        ["Investment", f"€{projects[0]['investment']:,}", f"€{projects[1]['investment']:,}", f"€{projects[2]['investment']:,}"],
        ["NPV (5 years)", f"€{projects[0]['npv']:,.2f}", f"€{projects[1]['npv']:,.2f}", f"€{projects[2]['npv']:,.2f}"],
        ["Payback Period", f"{projects[0]['payback_months']} months", f"{projects[1]['payback_months']} months", f"{projects[2]['payback_months']} months"],
        ["ROI (using NPV)", f"{projects[0]['roi']:.2f}%", f"{projects[1]['roi']:.2f}%", f"{projects[2]['roi']:.2f}%"],
    ]
    
    col_labels = ["Criterion", "Project A\nSmartwatch", "Project B\nLocal Gov", "Project C\nVending Machine"]
    
    table = ax.table(
        cellText=comparison_data,
        colLabels=col_labels,
        cellLoc='center',
        loc='center',
        bbox=[0.05, 0.35, 0.9, 0.55]
    )
    
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.0, 2.2)
    
    # Style header
    for j in range(4):
        cell = table[(0, j)]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
        cell.set_height(0.15)
    
    # Style cells and highlight best values
    for i in range(1, 5):
        for j in range(4):
            cell = table[(i, j)]
            if j == 0:
                cell.set_facecolor('#F2F2F2')
                cell.set_text_props(fontweight='bold')
            elif i == 2 and projects[j-1]['npv'] == best_npv:  # Best NPV
                cell.set_facecolor('#C6EFCE')
                cell.set_text_props(fontweight='bold')
            elif i == 3 and projects[j-1]['payback_months'] == best_payback:  # Best Payback
                cell.set_facecolor('#C6EFCE')
                cell.set_text_props(fontweight='bold')
            elif i == 4 and projects[j-1]['roi'] == best_roi:  # Best ROI
                cell.set_facecolor('#C6EFCE')
                cell.set_text_props(fontweight='bold')
            elif i % 2 == 0:
                cell.set_facecolor('#D6DCE5')
    
    # Legend
    ax.text(0.5, 0.22, "[Green] = Best value for criterion", 
            transform=ax.transAxes, fontsize=11, ha='center',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#C6EFCE', edgecolor='#70AD47'))
    
    plt.tight_layout()
    filepath = os.path.join(OUTPUT_DIR, "project_comparison.png")
    plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close()
    print(f"Saved: {filepath}")


def export_scoring_system(projects):
    """Export scoring/ranking system as image."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Rankings
    by_npv = sorted(projects, key=lambda x: x['npv'], reverse=True)
    by_payback = sorted(projects, key=lambda x: x['payback_months'])
    by_roi = sorted(projects, key=lambda x: x['roi'], reverse=True)
    
    # Calculate scores
    scores = {p['name']: 0 for p in projects}
    rankings = {"NPV": by_npv, "Payback": by_payback, "ROI": by_roi}
    
    for ranking in rankings.values():
        for i, p in enumerate(ranking):
            scores[p['name']] += (3 - i)
    
    fig, ax = plt.subplots(figsize=(16, 12))
    ax.axis('off')
    ax.set_title("Project Ranking & Scoring System", fontsize=18, fontweight='bold', pad=20)
    
    # Rankings table
    ranking_data = []
    for criterion, ranking in rankings.items():
        row = [criterion]
        for p in ranking:
            rank = ranking.index(p) + 1
            if criterion == "NPV":
                row.append(f"{rank}. {p['name']}: €{p['npv']:,.2f}")
            elif criterion == "Payback":
                row.append(f"{rank}. {p['name']}: {p['payback_months']} months")
            else:
                row.append(f"{rank}. {p['name']}: {p['roi']:.2f}%")
        ranking_data.append(row)
    
    ranking_table = ax.table(
        cellText=ranking_data,
        colLabels=["Criterion", "1st Place (3 pts)", "2nd Place (2 pts)", "3rd Place (1 pt)"],
        cellLoc='center',
        loc='upper center',
        bbox=[0.02, 0.55, 0.96, 0.35]
    )
    
    ranking_table.auto_set_font_size(False)
    ranking_table.set_fontsize(10)
    ranking_table.scale(1.0, 2.0)
    
    # Style ranking table header
    for j in range(4):
        cell = ranking_table[(0, j)]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    
    # Style ranking cells
    colors_by_col = ['#F2F2F2', '#C6EFCE', '#FFFFCC', '#FFDDC1']
    for i in range(1, 4):
        for j in range(4):
            cell = ranking_table[(i, j)]
            cell.set_facecolor(colors_by_col[j])
            if j == 1:
                cell.set_text_props(fontweight='bold')
    
    # Scoring table
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    score_data = [[name, f"{score} points"] for name, score in sorted_scores]
    
    # Add winner indicator
    score_data[0][0] = f"★ {score_data[0][0]} (WINNER)"
    
    score_table = ax.table(
        cellText=score_data,
        colLabels=["Project", "Total Score"],
        cellLoc='center',
        loc='center',
        bbox=[0.25, 0.25, 0.5, 0.22]
    )
    
    score_table.auto_set_font_size(False)
    score_table.set_fontsize(12)
    score_table.scale(1.0, 2.2)
    
    # Style score table
    for j in range(2):
        cell = score_table[(0, j)]
        cell.set_facecolor('#4472C4')
        cell.set_text_props(color='white', fontweight='bold')
    
    # Highlight winner
    for j in range(2):
        cell = score_table[(1, j)]
        cell.set_facecolor('#C6EFCE')
        cell.set_text_props(fontweight='bold')
    
    for i in range(2, 4):
        for j in range(2):
            cell = score_table[(i, j)]
            cell.set_facecolor('#FFFFFF' if i % 2 == 0 else '#F2F2F2')
    
    # Recommendation box
    winner = sorted_scores[0][0]
    winner_project = next(p for p in projects if p['name'] == winner)
    
    recommendation = f"""
RECOMMENDATION: {winner} ({winner_project['description']})

Justification:
• Highest ROI ({winner_project['roi']:.2f}%) - Best return per euro invested
• Fastest Payback ({winner_project['payback_months']} months) - Lowest financial risk  
• Lowest Investment (€{winner_project['investment']:,}) - Minimal capital requirement
• Strong NPV (€{winner_project['npv']:,.2f}) - Competitive absolute returns

{winner} offers the best balance of high returns, excellent capital 
efficiency, and low risk due to its quick payback period.
"""
    
    ax.text(0.5, 0.08, recommendation, transform=ax.transAxes,
            fontsize=11, verticalalignment='top', horizontalalignment='center',
            family='monospace',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#E2EFDA', edgecolor='#70AD47', linewidth=2))
    
    plt.tight_layout()
    filepath = os.path.join(OUTPUT_DIR, "project_scoring.png")
    plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close()
    print(f"Saved: {filepath}")


def main():
    """Run the complete project comparison analysis."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Calculate all projects
    projects = [
        calculate_project_a(),
        calculate_project_b(),
        calculate_project_c()
    ]
    
    # Export individual business analysis for each project
    for project in projects:
        export_project_analysis(project)
    
    # Export comparison table
    export_comparison_table(projects)
    
    # Export scoring system
    export_scoring_system(projects)
    
    print(f"\nAll project comparison images saved to '{OUTPUT_DIR}/' folder!")


if __name__ == "__main__":
    main()
